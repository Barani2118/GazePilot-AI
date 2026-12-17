"""Simple Windows desktop launcher for GazePilot AI modules."""
from pathlib import Path
import subprocess, sys, csv
import tkinter as tk
from tkinter import messagebox

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
PROFILES = ROOT / "profiles"

class Dashboard:
    def __init__(self, root):
        self.root = root
        self.proc = None
        root.title("GazePilot AI - Accessibility Control Center")
        root.geometry("760x590")
        root.minsize(680, 540)
        root.configure(bg="#0d1726")
        tk.Label(root, text="GazePilot AI", bg="#0d1726", fg="#8bd5ff",
                 font=("Segoe UI", 28, "bold")).pack(anchor="w", padx=28, pady=(24, 0))
        tk.Label(root, text="WEBCAM-BASED HANDS-FREE COMPUTER CONTROL", bg="#0d1726", fg="#b8c7d9",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=30, pady=(0, 20))
        panel = tk.Frame(root, bg="#17263a", padx=20, pady=18)
        panel.pack(fill="x", padx=25)
        tk.Label(panel, text="User profile", bg="#17263a", fg="white", font=("Segoe UI", 11)).grid(row=0,column=0,sticky="w")
        self.profile = tk.StringVar(value="default")
        tk.Entry(panel, textvariable=self.profile, font=("Segoe UI", 12), width=22).grid(row=0,column=1,padx=12,sticky="w")
        tk.Label(panel, text="Camera index", bg="#17263a", fg="white", font=("Segoe UI", 11)).grid(row=1,column=0,sticky="w",pady=12)
        self.camera = tk.StringVar(value="0")
        tk.Entry(panel, textvariable=self.camera, font=("Segoe UI", 12), width=6).grid(row=1,column=1,padx=12,sticky="w")
        self.status = tk.Label(root, text="● CONTROL STOPPED", bg="#0d1726", fg="#ffbd69", font=("Segoe UI", 11, "bold"))
        self.status.pack(anchor="w", padx=30, pady=18)
        self.button(root, "START EYE CONTROL  ·  CALIBRATE / MOVE CURSOR", self.start, "#147d92")
        self.button(root, "OPEN VIRTUAL KEYBOARD", self.keyboard, "#27496d")
        self.button(root, "VIEW ACTIVITY REPORT", self.report, "#27496d")
        self.button(root, "RESET CALIBRATION FOR THIS PROFILE", self.reset, "#69445b")
        self.button(root, "STOP EYE CONTROL", self.stop, "#8c3948")
        tk.Label(root, text="Keyboard-free mode: use the always-on-top gaze toolbar. Hold your gaze on a screen target to select it. PAUSE / RESUME and two-step EXIT are available by gaze. Physical input remains an emergency fallback.",
                 bg="#0d1726", fg="#aab7c8", justify="left", font=("Segoe UI", 9), wraplength=700).pack(anchor="w", padx=30, pady=18)
        root.protocol("WM_DELETE_WINDOW", self.close)

    def button(self, parent, label, command, color):
        tk.Button(parent, text=label, command=command, bg=color, fg="white", activebackground="#316b88",
                  activeforeground="white", relief="flat", font=("Segoe UI", 11, "bold"), pady=12).pack(fill="x", padx=28, pady=5)

    def model_path(self):
        name = "".join(c for c in self.profile.get().strip() if c.isalnum() or c in "-_ ").strip().replace(" ", "_")
        if not name: name = "default"
        PROFILES.mkdir(exist_ok=True)
        return PROFILES / f"{name}_gaze_model.pkl"

    def start(self):
        if self.proc and self.proc.poll() is None:
            messagebox.showinfo("GazePilot AI", "Eye control is already running."); return
        try: camera = int(self.camera.get())
        except ValueError: messagebox.showerror("Invalid camera", "Camera index must be a number."); return
        cmd = [sys.executable, "-m", "eyetrax.app.eye_control", "--camera", str(camera), "--model-file", str(self.model_path())]
        self.proc = subprocess.Popen(cmd, cwd=ROOT)
        self.status.config(text="● CONTROL STARTED — follow calibration instructions", fg="#73e0a1")

    def keyboard(self):
        subprocess.Popen([sys.executable, "-m", "eyetrax.app.keyboard"], cwd=ROOT)

    def report(self):
        path = DATA / "activity.csv"
        if not path.exists():
            messagebox.showinfo("Activity report", "No activity recorded yet. Start eye control first."); return
        with path.open(encoding="utf-8") as f: rows = list(csv.DictReader(f))
        counts = {}
        for row in rows: counts[row["event"]] = counts.get(row["event"], 0) + 1
        summary = "\n".join(f"{k}: {v}" for k,v in sorted(counts.items())) or "No events yet"
        messagebox.showinfo("Activity report", f"Recorded actions: {len(rows)}\n\n{summary}\n\nCSV: {path}")

    def reset(self):
        path = self.model_path()
        if path.exists() and messagebox.askyesno("Reset calibration", f"Delete calibration for profile '{self.profile.get()}'? You will calibrate again next time."):
            path.unlink(); messagebox.showinfo("Calibration", "Calibration removed. It will be recreated on next start.")
        elif not path.exists(): messagebox.showinfo("Calibration", "No saved calibration exists for this profile yet.")

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate(); self.proc = None
        self.status.config(text="● CONTROL STOPPED", fg="#ffbd69")

    def close(self):
        self.stop(); self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk(); Dashboard(root); root.mainloop()

def main():
    root = tk.Tk()
    Dashboard(root)
    root.mainloop()
