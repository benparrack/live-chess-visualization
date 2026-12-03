# Live chess visualization

Display Lichess games as an 8×8 grid of colored LEDs. You can run the included desktop simulator without a Raspberry Pi or Sense HAT.

## Quick start on macOS

You need Python 3 with Tkinter and a desktop session. The basic `colorchess.py` simulation uses only Python's standard library; no `pip install`, Sense HAT drivers, API key, or virtual environment is required for that mode. The full menu and openings scripts also need the `chess` package; see the menu setup below.

First check whether Python is already installed:

```sh
command -v python3
python3 --version
```

For example, `/opt/homebrew/bin/python3` reporting `Python 3.14.7` is an existing Homebrew Python installation. Use it for the commands below. A `python` alias pointing to `python3` is fine; these instructions explicitly use `python3`.

Check whether that interpreter already has Tkinter:

```sh
python3 -m tkinter
```

If a small test window opens, close it and continue to the replay command below. No installation is needed.

If this fails with `No module named 'tkinter'` or `'_tkinter'`, install the matching Tkinter package. For Homebrew Python 3.14.x:

```sh
brew install python-tk@3.14
python3 -m tkinter
```

Match the package's major/minor version to `python3 --version` (for example, `python-tk@3.13` for Python 3.13.x). Homebrew may also update Python to a compatible patch release while installing the package.

Only if `python3` is missing, install Python and Tkinter together:

```sh
brew install python@3.14 python-tk@3.14
python3 -m tkinter
```

From the repository root, start with the bundled offline replay:

```sh
cd chessproj
python3 pisim.py colorchess.py capture.ndjson
```

An 8×8 LED window opens and plays the saved games repeatedly. This mode needs no internet connection. Close the window to stop the simulator and its child process.

See the [Python Tkinter documentation](https://docs.python.org/3/library/tkinter.html) and [Homebrew Python setup](https://formulae.brew.sh/formula/python%403.14).

## Quick start on Raspberry Pi

Install the dependencies system-wide **on the Pi**:

```sh
sudo apt update
sudo apt install python3-pip sense-hat
sudo /usr/bin/python3 -m pip install --break-system-packages chess
```

The `chess` package supplies the chess rules used by `openings_mode.py` and `openings_server.py`. Because `menu.py` imports the openings mode at startup, it needs this package even when you only want live games. `--break-system-packages` explicitly permits this system-wide pip installation on Raspberry Pi OS Bookworm and newer. Sense HAT and Bluetooth dependencies are installed through `apt`.

If you just installed the Sense HAT drivers, reboot before launching the menu. For Bluetooth speakers, also complete the one-time setup in [chessproj/bluetooth_speakers.md](chessproj/bluetooth_speakers.md).

From `chessproj/` on the Pi (for example, `cd /home/pi/git/live-chess-visualization/chessproj`), check the imports and launch the menu:

```sh
/usr/bin/python3 -c "import chess; from sense_hat import SenseHat; print('Dependencies OK')"
/usr/bin/python3 menu.py
```

Run the menu as your normal Pi user, without `sudo`. No virtual environment or activation is needed on the Pi. On later runs, just use `/usr/bin/python3 menu.py`. To run the standalone openings web server, use `/usr/bin/python3 openings_server.py`.

See the [python-chess installation instructions](https://pypi.org/project/chess/) and [pip's system installation option](https://pip.pypa.io/en/stable/cli/pip_install/#cmdoption-break-system-packages).

## Watch live games

From `chessproj/`, omit the capture filename:

```sh
python3 pisim.py colorchess.py
```

This streams Lichess TV over the internet, starting with the blitz channel (bullet was too fast to follow in testing). Connection errors appear in the terminal, and the program retries automatically.

To switch between Lichess TV (`colorchess.py`) and following our own live game (`followchess.py`, set the username in `FOLLOW_USERS`) with Left / Right, run the menu instead:

For the simulator, install the menu dependency once from `chessproj/`, then launch with the same environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install chess
.venv/bin/python pisim.py menu.py
```

On the Pi, complete the system-wide Raspberry Pi setup above, then run from `chessproj/`:

```sh
/usr/bin/python3 menu.py
```

In `menu.py`, clicking the joystick in opens the Bluetooth speaker screen: blue ripples while it searches, then the speakers it found, one at a time with the name scrolling. Up / Down moves through the list, a click connects that speaker (pairing it first if needed) and makes it the Pi's sound output, and `BACK` returns to the chess. On the Pi it needs the one-time setup in [chessproj/bluetooth_speakers.md](chessproj/bluetooth_speakers.md); in the simulator it shows `NO BLUETOOTH` unless the machine has BlueZ and `python3-dbus`.

### Start automatically on power-up

Complete the Raspberry Pi dependency setup first and stop any menu running in your terminal with Ctrl+C. Then, **from the repository root** on the Pi, run the following as your normal user. If you are in `chessproj/`, run `cd ..` first.

The service uses `/usr/bin/python3`, which can access the system-wide dependencies installed above:

```sh
sh chessproj/autostart.sh       # asks for the sudo password once, for loginctl
```

If you previously created `~/.config/systemd/user/chess-panel.service.d/python.conf` using the earlier virtual environment instructions, remove that file before running `autostart.sh` again so the service uses its default system Python.

It installs a `chess-panel` systemd user service and starts it right away. Holding the stick in for 2s still quits until the next power-up. Useful commands:

```sh
systemctl --user status chess-panel     # is it running, and its recent output
systemctl --user stop chess-panel       # free the LEDs, e.g. for openings_server.py
systemctl --user start chess-panel      # start it again
sh chessproj/autostart.sh off           # turn autostart off
```

After a `git pull`, run `systemctl --user restart chess-panel` to pick up the new code.

## Controls

Focus the simulator window to use the keyboard:

| Key | Action |
| --- | --- |
| Left / Right | `menu.py`: switch between TV and our game. `colorchess.py` alone: cycle TV channels (featured, bullet, blitz, rapid) |
| Up / Down | Increase / decrease brightness |
| Enter | `menu.py`: open the Bluetooth speaker screen (hold the stick in for 2s on the Pi to quit). Other scripts: clear the LEDs and quit |
| r | Restart the program |
| Close window | Stop the simulator and the chess program |

Channel and mode changes take effect within a fraction of a second, even while a network request is still connecting. Brightness changes appear on the next rendered frame.

Saving a top-level `.py` file in `chessproj/` or editing `chessproj/sim/sense_hat.py` automatically restarts the program.

## Other previews

Run these from `chessproj/`:

```sh
# Starting chess position, displayed for 20 seconds
python3 pisim.py colortest.py

# Piece-color legend, displayed for 30 seconds
python3 pisim.py legend.py

# Alternative visualization using side colors and piece brightness
python3 pisim.py lichess.py capture.ndjson
```

When a preview finishes, the viewer stays open; press `r` to run it again.

## How the simulation works

`pisim.py` opens the Tkinter window and launches the chosen script with `sim/` on its Python import path. This substitutes the bundled `sim/sense_hat.py` for the real hardware module and passes LED frames and joystick events between the processes.

Launch through `pisim.py`: running `colorchess.py` directly expects the real `sense_hat` module. The simulator displays LEDs and joystick input; hardware rotation is ignored.

## Troubleshooting

- **`No module named 'tkinter'` or `'_tkinter'`:** install Tkinter for the Python interpreter you are using. For the Homebrew setup above, use `brew install python-tk@3.14` and launch with `python3`. Tkinter is not installed through `pip`.
- **`No module named 'chess'`:** on the Pi, run `sudo /usr/bin/python3 -m pip install --break-system-packages chess`, then launch with `/usr/bin/python3 menu.py`. For the simulator, follow the menu dependency setup above and use `.venv/bin/python pisim.py menu.py`.
- **`externally-managed-environment`:** for the Pi's system-wide installation, include `--break-system-packages` in the pip command shown above. The macOS simulator menu uses its separate environment.
- **`No module named 'sense_hat'`:** on the Pi, run `sudo apt install sense-hat` and launch with `/usr/bin/python3`. For the simulator, use `python3 pisim.py colorchess.py capture.ndjson` so it supplies the hardware replacement.
- **No display / `$DISPLAY` error:** run from a graphical desktop session. The viewer needs a windowing environment.
- **Live mode stays blank or reports stream errors:** try the offline replay first to check the simulator independently of the network.
- **Windows:** the current launcher uses POSIX file descriptors (`pass_fds`) and targets macOS/Linux. On Windows, use a Linux desktop environment with GUI support or adapt the launcher.

## Bluetooth speakers on the Pi

Click the joystick in while `menu.py` runs, or use the standalone [Sense HAT Bluetooth speaker picker](chessproj/bluetooth_speakers.md), to scan, select, pair, connect, and test a speaker using the LED matrix and joystick. Run the standalone picker separately from the chess display.
