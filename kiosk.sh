#!/bin/bash
# Dashboard kiosk launcher.
# Keeps the display awake, waits for the local server to be ready,
# then opens Chrome in true kiosk mode.
#
# To run manually: bash ~/Claudey/kiosk.sh
# To install as a login item: load com.dashboard.kiosk.plist via launchctl

# Prevent the display from sleeping while this script is running
/usr/bin/caffeinate -d &

# Wait until the local server is accepting connections (up to 30 seconds)
MAX_WAIT=30
i=0
until /usr/bin/curl -sf http://localhost:8080 > /dev/null 2>&1; do
    sleep 1
    i=$((i + 1))
    if [ "$i" -ge "$MAX_WAIT" ]; then
        echo "$(date): Server did not start within ${MAX_WAIT}s. Giving up." >&2
        exit 1
    fi
done

echo "$(date): Server ready. Launching kiosk."

CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

if [ -f "$CHROME" ]; then
    # True kiosk mode: fullscreen, no address bar, no escape, no crash dialogs
    exec "$CHROME" \
        --kiosk \
        --app=http://localhost:8080 \
        --noerrdialogs \
        --disable-infobars \
        --disable-session-crashed-bubble \
        --disable-restore-session-state \
        --disable-features=TranslateUI
else
    # Fallback: Safari via AppleScript
    echo "$(date): Chrome not found, falling back to Safari."
    osascript <<'ASEOF'
    tell application "Safari"
        activate
        open location "http://localhost:8080"
        delay 1
    end tell
    tell application "System Events"
        keystroke "f" using {command down, control down}
    end tell
ASEOF
fi
