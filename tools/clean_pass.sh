# Sets KP to the Android key password without anything pasted around it (brackets, spaces, line breaks, note text).
KP=$(printf '%s' "${ANDROID_KEY_PASS:-}" | tr -d '[:space:]' | LC_ALL=C grep -oaE '[A-Za-z0-9_-]{16,}' | head -1 || true)
[ -n "$KP" ] || KP="${ANDROID_KEY_PASS:-}"
echo "::add-mask::$KP"
export KP
