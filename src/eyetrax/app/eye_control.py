"""Keyboard-free Windows eye control using gaze + dwell selection."""
from __future__ import annotations
import numpy as np
import cv2
import argparse
import csv
import subprocess
import sys
import time
from pathlib import Path
from eyetrax import GazeEstimator, run_9_point_calibration
from eyetrax.app.control_logic import DwellDetector, clamp
from eyetrax.app.gaze_toolbar import GazeToolbar
from eyetrax.utils.screen import get_screen_size
from eyetrax.utils.video import camera, iter_frames


def build_parser():
    p = argparse.ArgumentParser(description="Keyboard-free GazePilot gaze control")
    p.add_argument("--camera", type=int, default=0)
    p.add_argument("--model-file", default="profiles/default_gaze_model.pkl")
    p.add_argument("--dwell-seconds", type=float, default=1.1)
    p.add_argument("--dwell-radius", type=int, default=38)
    p.add_argument("--smoothing", type=float, default=0.30)
    p.add_argument("--deadzone", type=int, default=3)
    p.add_argument("--no-toolbar", action="store_true", help="Testing only; disables gaze toolbar")
    return p


def run():
    args = build_parser().parse_args()
    try:
        import pyautogui
    except ImportError as exc:
        raise SystemExit('Install control dependencies with: python -m pip install -e ".[control]"') from exc

    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.01
    sw, sh = get_screen_size()
    model_path = Path(args.model_file)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    estimator = GazeEstimator(model_name="ridge")
    toolbar = None
    try:
        if model_path.is_file():
            estimator.load_model(model_path)
        else:
            print("[GazePilot] Starting 9-point calibration. Keep your face visible and follow each target.")
            run_9_point_calibration(estimator, camera_index=args.camera)
            if not hasattr(estimator.model.scaler, "mean_"):
                raise RuntimeError("Calibration did not finish. Please restart and repeat calibration.")
            estimator.save_model(model_path)

        if not args.no_toolbar:
            toolbar = GazeToolbar(sw, sh)
            toolbar.status_text(f"ACTIVE · HOLD GAZE FOR {args.dwell_seconds:.1f}s TO SELECT")
        dwell = DwellDetector(args.dwell_seconds, args.dwell_radius)
        toolbar_dwell = DwellDetector(args.dwell_seconds, args.dwell_radius)
        paused = False
        exit_confirm = False
        next_click = "left"
        drag_mode = False
        dragging = False
        last_pointer = None
        smooth = None
        last_toolbar_action = None
        toolbar_rearm_at = 0.0
        log_path = Path("data") / "activity.csv"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        if not log_path.exists():
            with log_path.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(["timestamp", "event", "x", "y"])

        def record(event, point=None):
            with log_path.open("a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow([time.strftime("%Y-%m-%d %H:%M:%S"), event,
                                        point[0] if point else "", point[1] if point else ""])

        def toolbar_action(action, point):
            nonlocal paused, exit_confirm, next_click, drag_mode, dragging, toolbar_rearm_at
            if action == "pause":
                if exit_confirm:
                    exit_confirm = False
                    toolbar.exit_mode("normal")
                else:
                    paused = not paused
                toolbar.pause_label("RESUME" if paused else "PAUSE")
                toolbar.status_text("PAUSED — LOOK AT RESUME OR EXIT" if paused else "ACTIVE — DWELL ON A TARGET TO SELECT")
                if paused and dragging:
                    pyautogui.mouseUp()
                    dragging = False
                    drag_mode = False
                dwell.reset()
                record("resume" if not paused else "pause", point)
            elif action in ("left", "right", "double"):
                next_click = action
                toolbar.status_text(f"NEXT SCREEN DWELL: {action.upper()} CLICK")
                record(f"select_{action}_click", point)
            elif action in ("scroll_up", "scroll_down"):
                if not paused:
                    pyautogui.scroll(4 if action == "scroll_up" else -4)
                    record(action, point)
            elif action == "drag":
                drag_mode = not drag_mode
                if not drag_mode and dragging:
                    pyautogui.mouseUp(); dragging = False
                toolbar.status_text("DRAG: DWELL START POINT, THEN DWELL DROP POINT" if drag_mode else "DRAG MODE OFF")
                record("drag_mode_on" if drag_mode else "drag_mode_off", point)
            elif action == "type":
                if not paused:
                    keyboard = [sys.executable, "-m", "eyetrax.app.keyboard"]
                    subprocess.Popen(keyboard, cwd=Path(__file__).resolve().parents[3])
                    toolbar.status_text("VIRTUAL KEYBOARD OPENED — SELECT KEYS BY GAZE")
                    record("open_virtual_keyboard", point)
            elif action == "exit":
                if exit_confirm:
                    if dragging: pyautogui.mouseUp()
                    raise SystemExit(0)
                exit_confirm = True
                toolbar.exit_mode("confirm")
                record("exit_confirmation_requested", point)
            toolbar_rearm_at = time.monotonic() + 0.65

        with camera(args.camera) as cap:
            for frame in iter_frames(cap):
                now = time.monotonic()
                features, _ = estimator.extract_features(frame)
                gaze_point = None
                if features is not None:
                    prediction = estimator.predict(np.asarray([features]))[0]
                    raw = clamp(prediction, sw, sh)
                    smooth = np.asarray(raw, dtype=float) if smooth is None else (
                        np.clip(args.smoothing, .05, 1.0) * np.asarray(raw) +
                        (1 - np.clip(args.smoothing, .05, 1.0)) * smooth)
                    gaze_point = clamp(smooth, sw, sh)

                if gaze_point is not None and toolbar is not None:
                    action = toolbar.hit_test(gaze_point)
                    if action is not None:
                        dwell.reset()
                        if action != last_toolbar_action and now >= toolbar_rearm_at:
                            if toolbar_dwell.update(gaze_point, now):
                                toolbar_action(action, gaze_point)
                                toolbar_dwell.reset()
                                last_toolbar_action = action
                        else:
                            toolbar_dwell.reset()
                    else:
                        toolbar_dwell.reset()
                        last_toolbar_action = None
                        if not paused:
                            if last_pointer is None or (abs(gaze_point[0]-last_pointer[0]) > args.deadzone or abs(gaze_point[1]-last_pointer[1]) > args.deadzone):
                                pyautogui.moveTo(*gaze_point, duration=0)
                            last_pointer = gaze_point
                            if dwell.update(gaze_point, now):
                                if drag_mode:
                                    if not dragging:
                                        pyautogui.moveTo(*gaze_point); pyautogui.mouseDown(); dragging = True
                                        record("drag_start", gaze_point)
                                    else:
                                        pyautogui.moveTo(*gaze_point); pyautogui.mouseUp(); dragging = False
                                        record("drag_drop", gaze_point)
                                elif next_click == "right":
                                    pyautogui.click(button="right"); record("right_dwell_click", gaze_point); next_click = "left"
                                elif next_click == "double":
                                    pyautogui.doubleClick(); record("double_dwell_click", gaze_point); next_click = "left"
                                else:
                                    pyautogui.click(); record("left_dwell_click", gaze_point)
                                # Keep the detector latched until gaze leaves this target;
                                # otherwise a held gaze would repeat-click every dwell interval.
                    if paused and action is None:
                        dwell.reset()
                else:
                    dwell.reset(); toolbar_dwell.reset()

                # Camera preview is informational only; all normal actions are gaze-driven.
                preview = frame.copy()
                cv2.putText(preview, "GazePilot AI | PAUSED" if paused else "GazePilot AI | GAZE CONTROL ACTIVE",
                            (14, 28), cv2.FONT_HERSHEY_SIMPLEX, .65, (70, 220, 140), 2)
                if gaze_point:
                    cv2.putText(preview, f"Gaze: {gaze_point}", (14, 56), cv2.FONT_HERSHEY_SIMPLEX, .5, (255,255,255), 1)
                cv2.imshow("GazePilot AI Camera Monitor (close with gaze toolbar)", preview)
                # ESC remains emergency-only; it is not required for normal operation.
                if cv2.waitKey(1) & 0xFF == 27:
                    break
    except pyautogui.FailSafeException:
        print("[GazePilot] Emergency failsafe triggered; stopping safely.")
    finally:
        try:
            if 'dragging' in locals() and dragging:
                pyautogui.mouseUp()
        except Exception:
            pass
        if toolbar is not None:
            toolbar.close()
        estimator.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    run()
