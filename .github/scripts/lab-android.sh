adb install -g app/android/app/build/outputs/apk/debug/app-debug.apk
adb shell pm grant com.yonatino.klivox android.permission.RECORD_AUDIO
adb emu avd hostmicon || true
adb logcat -c
adb shell am start -n com.yonatino.klivox/.MainActivity
sleep 50
adb logcat -d | grep -E "KLAB|FATAL|AndroidRuntime" | cut -c1-420
adb shell input keyevent KEYCODE_HOME; sleep 4; adb logcat -c; adb shell am start -n com.yonatino.klivox/.MainActivity; sleep 9
echo "--- after leaving and returning"; adb logcat -d | grep -E "KLAB|FATAL" | cut -c1-300
