package com.yonatino.klivoxmic;

import android.Manifest;
import android.content.Context;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioRecord;
import android.media.MediaRecorder;
import android.util.Base64;

import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;

import java.nio.ByteBuffer;
import java.nio.ByteOrder;

/**
 * The tuner's microphone, taken straight from Android (AudioRecord) instead of through the web view.
 * Raw samples go to the web tuner, which keeps its own pitch detection.
 * Events: "pcm" { d: base64 Float32 little-endian mono samples, rate } and "state" { state, why }.
 */
@CapacitorPlugin(
    name = "KlivoxMic",
    permissions = { @Permission(strings = { Manifest.permission.RECORD_AUDIO }, alias = "microphone") }
)
public class KlivoxMicPlugin extends Plugin {
    private AudioRecord rec;
    private Thread reader;
    private volatile boolean running;

    @PluginMethod
    public void start(PluginCall call) {
        if (getPermissionState("microphone") != PermissionState.GRANTED) {
            requestPermissionForAlias("microphone", call, "micPermission");
            return;
        }
        begin(call);
    }

    @PermissionCallback
    private void micPermission(PluginCall call) {
        if (getPermissionState("microphone") == PermissionState.GRANTED) begin(call);
        else call.reject("Microphone permission denied", "NotAllowedError");
    }

    private synchronized void begin(PluginCall call) {
        stopRecording();
        // the plain signal first (no automatic gain or noise suppression). Some phones offer it but deliver silence,
        // so each new attempt after a silent one uses a more ordinary source
        int attempt = call.getInt("attempt", 0);
        AudioManager am = (AudioManager) getContext().getSystemService(Context.AUDIO_SERVICE);
        boolean plain = am != null && "true".equals(am.getProperty(AudioManager.PROPERTY_SUPPORT_AUDIO_SOURCE_UNPROCESSED));
        int[] sources = plain
            ? new int[] { MediaRecorder.AudioSource.UNPROCESSED, MediaRecorder.AudioSource.VOICE_RECOGNITION, MediaRecorder.AudioSource.MIC }
            : new int[] { MediaRecorder.AudioSource.VOICE_RECOGNITION, MediaRecorder.AudioSource.MIC };
        int source = sources[Math.max(0, attempt) % sources.length];
        int rate = 48000;
        int min = AudioRecord.getMinBufferSize(rate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_FLOAT);
        if (min <= 0) {
            rate = 44100;
            min = AudioRecord.getMinBufferSize(rate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_FLOAT);
        }
        AudioRecord r;
        try {
            r = new AudioRecord(source, rate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_FLOAT, Math.max(min, 16384 * 4));
        } catch (SecurityException e) {
            call.reject("Microphone permission denied", "NotAllowedError");
            return;
        } catch (Exception e) {
            call.reject("Microphone could not start: " + e.getMessage(), "NotReadableError");
            return;
        }
        if (r.getState() != AudioRecord.STATE_INITIALIZED) {
            r.release();
            call.reject("Microphone is busy", "NotReadableError");
            return;
        }
        try {
            r.startRecording();
        } catch (Exception e) {
            r.release();
            call.reject("Microphone is busy", "NotReadableError");
            return;
        }
        rec = r;
        running = true;
        final int sampleRate = rate;
        reader = new Thread(() -> {
            float[] buf = new float[2048];
            ByteBuffer bytes = ByteBuffer.allocate(buf.length * 4).order(ByteOrder.LITTLE_ENDIAN);
            while (running) {
                int n = r.read(buf, 0, buf.length, AudioRecord.READ_BLOCKING);
                if (n <= 0) {
                    if (n < 0) {
                        JSObject s = new JSObject();
                        s.put("state", "failed");
                        s.put("why", "read error " + n);
                        notifyListeners("state", s);
                        try { Thread.sleep(200); } catch (InterruptedException e) { return; }
                    }
                    continue;
                }
                bytes.clear();
                for (int i = 0; i < n; i++) bytes.putFloat(buf[i]);
                JSObject o = new JSObject();
                o.put("d", Base64.encodeToString(bytes.array(), 0, n * 4, Base64.NO_WRAP));
                o.put("rate", sampleRate);
                notifyListeners("pcm", o);
            }
        }, "klivox-mic");
        reader.start();
        JSObject s = new JSObject();
        s.put("state", "running");
        s.put("rate", sampleRate);
        notifyListeners("state", s);
        JSObject res = new JSObject();
        res.put("sampleRate", sampleRate);
        call.resolve(res);
    }

    @PluginMethod
    public void stop(PluginCall call) {
        stopRecording();
        call.resolve();
    }

    private synchronized void stopRecording() {
        running = false;
        if (reader != null) {
            try { reader.join(500); } catch (InterruptedException e) { /* closing */ }
            reader = null;
        }
        if (rec != null) {
            try { rec.stop(); } catch (Exception e) { /* already stopped */ }
            rec.release();
            rec = null;
        }
    }

    @Override
    protected void handleOnDestroy() {
        stopRecording();
    }
}
