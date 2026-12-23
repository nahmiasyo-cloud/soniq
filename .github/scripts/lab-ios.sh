APP=$(ls -d app/ios/App/dd/Build/Products/Debug-iphonesimulator/*.app | head -1)
ID=$(xcrun simctl list devices available | grep -E "iPhone 1[5-9]" | head -1 | grep -oE "[0-9A-F-]{36}")
xcrun simctl boot $ID; xcrun simctl bootstatus $ID -b >/dev/null
xcrun simctl install $ID "$APP"; xcrun simctl privacy $ID grant microphone com.yonatino.klivox
(xcrun simctl launch --console-pty --terminate-running-process $ID com.yonatino.klivox > /tmp/ios.log 2>&1 &)
for i in $(seq 1 50); do grep -q 'KLAB DONE' /tmp/ios.log && break; sleep 10; done; sleep 5; grep -E "KLAB|rror|crash|xception" /tmp/ios.log | cut -c1-420 | head -60
echo "--- lines:"; wc -l /tmp/ios.log; tail -15 /tmp/ios.log | cut -c1-300
xcrun simctl listapps $ID | grep -c klivox
xcrun simctl spawn $ID launchctl list | grep -i klivox || echo "APP NOT RUNNING"
ls ~/Library/Logs/DiagnosticReports 2>/dev/null | tail -5
