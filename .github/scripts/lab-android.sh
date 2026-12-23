adb install -g app/android/app/build/outputs/apk/debug/app-debug.apk
adb shell pm grant com.yonatino.klivox android.permission.RECORD_AUDIO
adb emu avd hostmicon || true
pactl list short source-outputs; $ANDROID_HOME/emulator/emulator -help-audio | head -20; adb logcat -c
adb shell am start -n com.yonatino.klivox/.MainActivity
sleep 30; pactl list short source-outputs; pactl list source-outputs | grep -E 'application.name|Source:|Corked|Mute'; sleep 20
adb logcat -d | grep -E "KLAB|FATAL|AndroidRuntime" | cut -c1-420
adb shell input keyevent KEYCODE_HOME; sleep 4; adb logcat -c; adb shell am start -n com.yonatino.klivox/.MainActivity; sleep 9
echo "--- after leaving and returning"; adb logcat -d | grep -E "KLAB|FATAL" | cut -c1-300
