import Foundation
import Capacitor
import AVFoundation
import UIKit

/// The tuner's microphone, taken straight from iOS (AVAudioEngine) instead of through the web view.
/// Inside the app, the web view's microphone often reaches Web Audio as silence (a known WebKit problem),
/// so this plugin hands the raw samples to the web tuner, which keeps its own pitch detection.
/// Events: "pcm" { d: base64 Float32 little-endian mono samples, rate } and "state" { state, why }.
@objc(KlivoxMicPlugin)
public class KlivoxMicPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "KlivoxMicPlugin"
    public let jsName = "KlivoxMic"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "start", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "stop", returnType: CAPPluginReturnPromise)
    ]

    private var engine: AVAudioEngine?
    private var wanted = false
    private var restartPending = false
    private let queue = DispatchQueue(label: "com.yonatino.klivox.mic")

    public override func load() {
        let nc = NotificationCenter.default
        nc.addObserver(self, selector: #selector(onInterruption(_:)), name: AVAudioSession.interruptionNotification, object: nil)
        nc.addObserver(self, selector: #selector(onActive(_:)), name: UIApplication.didBecomeActiveNotification, object: nil)
        nc.addObserver(self, selector: #selector(onReset(_:)), name: AVAudioSession.mediaServicesWereResetNotification, object: nil)
    }

    private func permission() -> AVAudioSession.RecordPermission { AVAudioSession.sharedInstance().recordPermission }

    @objc func start(_ call: CAPPluginCall) {
        switch permission() {
        case .granted:
            begin(call)
        case .denied:
            call.reject("Microphone permission denied", "NotAllowedError")
        default:
            AVAudioSession.sharedInstance().requestRecordPermission { ok in
                if ok { self.begin(call) } else { call.reject("Microphone permission denied", "NotAllowedError") }
            }
        }
    }

    private func begin(_ call: CAPPluginCall) {
        let attempt = call.getInt("attempt") ?? 0
        queue.async {
            self.wanted = true
            do {
                let rate = try self.startEngine(reset: attempt > 0)
                call.resolve(["sampleRate": rate])
            } catch {
                self.wanted = false
                self.stopEngine(restoreSession: true)
                call.reject("Microphone could not start: \(error.localizedDescription)", "NotReadableError")
            }
        }
    }

    @objc func stop(_ call: CAPPluginCall) {
        queue.async {
            self.wanted = false
            self.stopEngine(restoreSession: true)
            call.resolve()
        }
    }

    // runs on `queue`
    // reset: the microphone gave only silence, so the audio session itself is let go and taken again
    private func startEngine(reset: Bool = false) throws -> Double {
        stopEngine(restoreSession: false)
        let session = AVAudioSession.sharedInstance()
        if reset { try? session.setActive(false, options: .notifyOthersOnDeactivation) }
        // measurement mode: no automatic gain or voice processing, the plain signal a tuner needs
        try session.setCategory(.playAndRecord, mode: .measurement, options: [.defaultToSpeaker, .mixWithOthers, .allowBluetoothA2DP])
        try session.setActive(true)
        // right after the permission is given, or while headphones connect, iOS can report an input of 0 Hz for a moment
        var e = AVAudioEngine()
        var format = e.inputNode.inputFormat(forBus: 0)
        var tries = 0
        while (format.sampleRate <= 0 || format.channelCount == 0) && tries < 8 {
            Thread.sleep(forTimeInterval: 0.1)
            e = AVAudioEngine()
            format = e.inputNode.inputFormat(forBus: 0)
            tries += 1
        }
        if format.sampleRate <= 0 || format.channelCount == 0 {
            throw NSError(domain: "KlivoxMic", code: 1, userInfo: [NSLocalizedDescriptionKey: "no microphone input"])
        }
        let input = e.inputNode
        let rate = format.sampleRate
        // format nil = whatever the microphone gives. A format that no longer matches the hardware (AirPods, a call) crashes
        // the app, so each block carries its own sample rate instead
        input.installTap(onBus: 0, bufferSize: 2048, format: nil) { [weak self] buffer, _ in
            guard let self = self, let ch = buffer.floatChannelData else { return }
            let n = Int(buffer.frameLength)
            if n == 0 { return }
            let data = Data(bytes: ch[0], count: n * MemoryLayout<Float>.size)
            self.notifyListeners("pcm", data: ["d": data.base64EncodedString(), "rate": buffer.format.sampleRate])
        }
        NotificationCenter.default.addObserver(self, selector: #selector(onConfigChange(_:)), name: .AVAudioEngineConfigurationChange, object: e)
        e.prepare()
        try e.start()
        engine = e
        notifyListeners("state", data: ["state": "running", "rate": rate])
        return rate
    }

    // runs on `queue`
    private func stopEngine(restoreSession: Bool) {
        if let e = engine {
            NotificationCenter.default.removeObserver(self, name: .AVAudioEngineConfigurationChange, object: e)
            e.inputNode.removeTap(onBus: 0)
            e.stop()
            engine = nil
        }
        if restoreSession {
            // back to plain playback for the app's own sounds
            try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .default, options: [.mixWithOthers])
        }
    }

    // several notices can arrive together (a call ending also changes the route): one restart answers them all
    private func restart(_ why: String) {
        queue.async {
            guard self.wanted, !self.restartPending else { return }
            self.restartPending = true
            self.queue.asyncAfter(deadline: .now() + 0.2) {
                self.restartPending = false
                guard self.wanted else { return }
                self.notifyListeners("state", data: ["state": "restarting", "why": why])
                do { _ = try self.startEngine() } catch {
                    self.notifyListeners("state", data: ["state": "failed", "why": error.localizedDescription])
                }
            }
        }
    }

    // iOS does not promise to say when an interruption ends: on return to the app, check that the microphone runs
    @objc private func onActive(_ n: Notification) {
        queue.async {
            if self.wanted && !(self.engine?.isRunning ?? false) { self.restart("back in the app") }
        }
    }

    // a call, Siri or an alarm pauses the microphone; when it ends, listen again
    @objc private func onInterruption(_ n: Notification) {
        guard let raw = n.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,
              let type = AVAudioSession.InterruptionType(rawValue: raw) else { return }
        if type == .began {
            notifyListeners("state", data: ["state": "interrupted"])
        } else {
            restart("interruption ended")
        }
    }

    // iOS restarted its audio services: the old engine is gone
    @objc private func onReset(_ n: Notification) {
        queue.async { self.engine = nil }
        restart("media services reset")
    }

    // headphones plugged or unplugged, Bluetooth connected, sample rate changed: the engine stops by itself
    @objc private func onConfigChange(_ n: Notification) {
        restart("audio route changed")
    }
}
