# GazePilot AI — Keyboard-Free Eye-Gaze Computer Control

GazePilot AI is a Windows desktop accessibility prototype built on the open-source EyeTrax gaze estimator. It uses a regular webcam, MediaPipe face/eye landmarks and a personal calibration model to estimate gaze position. The default interaction method is **dwell selection**: look at a target and keep your gaze steady until the dwell timer completes.

> **Prototype notice:** this is experimental software, not a medical device or a guaranteed replacement for Windows accessibility tools. Webcam gaze accuracy varies with lighting, camera placement, glasses, head movement and individual users. Test first with harmless windows and keep the emergency physical-input fallback available.

## Keyboard-free workflow

1. Double-click `run_gazepilot.bat`. No terminal commands are needed after installation.
2. On first launch, complete the 9-point calibration by looking at each on-screen target.
3. The gaze pointer follows your eyes. Hold your gaze steady on a desktop target for about 1.1 seconds to left-click.
4. Use the always-on-top gaze toolbar near the bottom of the screen. Look at a toolbar button and hold your gaze to activate it.
5. `PAUSE` stops pointer movement and desktop clicks. The toolbar remains gaze-active; look at `RESUME` to continue.
6. `EXIT` asks for confirmation. Look away, then dwell on `EXIT` again to close the controller. This prevents an accidental exit.

## Gaze toolbar controls

| Toolbar item | Action |
|---|---|
| LEFT | Set the next desktop dwell to left-click (default) |
| RIGHT | Set the next desktop dwell to right-click, then return to left-click |
| DOUBLE | Set the next desktop dwell to double-click, then return to left-click |
| SCROLL ↑ / SCROLL ↓ | Scroll the active window up or down |
| DRAG | Toggle drag mode; dwell once to pick up, then dwell at the destination to drop |
| TYPE | Open the on-screen virtual keyboard |
| PAUSE / RESUME | Pause or resume gaze pointer and desktop actions |
| EXIT | Two-stage gaze confirmation, then exit |

The toolbar uses dwell selection too. After activating a toolbar item, move your gaze off that button and back to select it again. This prevents repeated activation while staring at one button.

## Virtual keyboard

Choose `TYPE` from the gaze toolbar. The on-screen keyboard contains letters, numbers, space, backspace, enter and clear controls. All keys can be selected with the same gaze-dwell interaction. Use **SEND TEXT TO PREVIOUS WINDOW** to send the prepared text to the application that was active before the keyboard was minimized. Secure desktop/UAC screens are not supported.

## Requirements

- Windows 10/11 (Windows 11 is the target environment)
- Python 3.11 x64
- Built-in or USB webcam
- Internet access during setup and first launch (Python packages and the MediaPipe face-landmarker model)

## Install

1. Extract the ZIP to a normal folder, for example `C:\GazePilot-AI`.
2. Install Python 3.11 x64 from <https://www.python.org/downloads/release/python-3119/>. Enable the Python Launcher during installation.
3. Double-click `INSTALL_WINDOWS.bat` and wait for it to finish.
4. Double-click `run_gazepilot.bat`.

## Optional VS Code / PowerShell setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[control]"
python -m eyetrax.app.eye_control --camera 0 --model-file profiles/default_gaze_model.pkl
```

If PowerShell blocks activation, use `INSTALL_WINDOWS.bat` instead; activation is not required by the batch launcher.

## Calibration and profiles

The first run performs a 9-point calibration and saves the model to `profiles/default_gaze_model.pkl`. Keep the webcam at eye level, sit at a consistent distance and keep your face visible. If the cursor drifts, improve front lighting and recalibrate by deleting the saved model file before relaunching. A new calibration file is created automatically.

## Activity log and privacy

Actions are logged locally to `data/activity.csv`. Calibration files are stored locally in `profiles/`. Webcam frames are processed locally by the application and are not uploaded by this project. The upstream EyeTrax code may download its MediaPipe model file on first use.

## Troubleshooting

- **Camera is black / unavailable:** close Camera, Teams, Zoom or browser tabs using the webcam. The default camera index is `0`; edit the `--camera 0` value in `run_gazepilot.bat` to `1` if another camera is required.
- **Gaze cursor drifts:** improve lighting, position the webcam at eye level, reduce head movement and recalibrate.
- **Toolbar does not appear:** confirm Tkinter is available in the Python installation and restart the controller.
- **Dependency installation fails:** use 64-bit Python 3.11 and rerun `INSTALL_WINDOWS.bat`.
- **Emergency stop:** physical mouse/keyboard input remains available as a fallback. PyAutoGUI's corner failsafe is also enabled.

## Upstream attribution

This project retains the original EyeTrax source by Chenkai Zhang (`ck-zhang/EyeTrax`) under the included MIT License. The original upstream README is preserved as `UPSTREAM_README.md`. Original project: <https://github.com/ck-zhang/EyeTrax>.
