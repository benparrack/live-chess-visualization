#!/bin/sh
# Make the Pi start menu.py by itself as soon as it gets power, no ssh needed.
# Run once on the Pi, from anywhere, as the normal user (not with sudo):
#     sh autostart.sh          turn autostart on (and start the panel now)
#     sh autostart.sh off      turn it off again
set -e
dir=$(cd "$(dirname "$0")" && pwd)
unit="$HOME/.config/systemd/user/chess-panel.service"

if [ "$1" = off ]; then
    systemctl --user disable --now chess-panel 2>/dev/null || true
    rm -f "$unit"
    systemctl --user daemon-reload
    echo "Autostart is off. Run menu.py by hand again: cd $dir && python3 menu.py"
    exit 0
fi

mkdir -p "$(dirname "$unit")"
# A user service (not a system one) so sounds reach this user's PipeWire,
# which is where a connected Bluetooth speaker lives.
cat > "$unit" <<EOF
[Unit]
Description=Sense HAT chess panel (menu.py)
After=pipewire.service pipewire-pulse.service wireplumber.service

[Service]
WorkingDirectory=$dir
ExecStart=/usr/bin/python3 menu.py
Environment=PYTHONUNBUFFERED=1
# A crash, or a Sense HAT that isn't ready yet early in boot, restarts it.
# Holding the stick in for 2s still quits for good, until the next power-up.
Restart=on-failure
RestartSec=5
# Stop it like Ctrl+C, so menu.py clears the LEDs on the way out.
KillSignal=SIGINT

[Install]
WantedBy=default.target
EOF

# Linger starts this user's services at boot, without anyone logging in.
sudo loginctl enable-linger "$USER"
systemctl --user daemon-reload
systemctl --user enable chess-panel
systemctl --user restart chess-panel

echo "Done: menu.py now starts on every power-up."
echo "  status / recent output:  systemctl --user status chess-panel"
echo "  stop it for now:         systemctl --user stop chess-panel"
echo "  turn autostart off:      sh $dir/autostart.sh off"
