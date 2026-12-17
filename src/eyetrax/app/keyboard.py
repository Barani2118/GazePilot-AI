"""Accessible on-screen keyboard. Buttons can be selected using gaze dwell."""
import tkinter as tk
import time
import sys

try:
    import ctypes
    _user32 = ctypes.windll.user32 if sys.platform == "win32" else None
    _previous_hwnd = _user32.GetForegroundWindow() if _user32 else None
except Exception:
    _user32 = None
    _previous_hwnd = None

KEYS = [
    list("1234567890"),
    list("QWERTYUIOP"),
    list("ASDFGHJKL"),
    list("ZXCVBNM"),
]

class VirtualKeyboard:
    def __init__(self, root):
        self.root = root
        root.title("GazePilot AI - Virtual Keyboard")
        root.geometry("900x430")
        root.minsize(720, 360)
        root.configure(bg="#101827")
        root.attributes("-topmost", True)
        tk.Label(root, text="GazePilot AI  /  VIRTUAL KEYBOARD", bg="#101827", fg="#8bd5ff",
                 font=("Segoe UI", 17, "bold")).pack(pady=(14, 8))
        self.output = tk.Entry(root, font=("Segoe UI", 20), relief="flat")
        self.output.pack(fill="x", padx=22, pady=10, ipady=12)
        board = tk.Frame(root, bg="#101827")
        board.pack(expand=True, fill="both", padx=15, pady=8)
        for row in KEYS:
            line = tk.Frame(board, bg="#101827")
            line.pack(expand=True, fill="both", pady=3)
            for key in row:
                self.add_key(line, key, lambda k=key: self.insert(k))
        line = tk.Frame(board, bg="#101827")
        line.pack(expand=True, fill="both", pady=3)
        for label, action, width in [("SPACE", lambda: self.insert(" "), 12),
                                     ("BACKSPACE", self.backspace, 12),
                                     ("ENTER", self.enter, 9),
                                     ("CLEAR", self.clear, 8)]:
            self.add_key(line, label, action, width)
        actions = tk.Frame(root, bg="#101827")
        actions.pack(fill="x", padx=22, pady=(4, 8))
        tk.Button(actions, text="SEND TEXT TO PREVIOUS WINDOW", command=self.send_to_previous_window,
                  bg="#147d92", fg="white", relief="flat", font=("Segoe UI", 11, "bold"),
                  pady=10).pack(side="left", expand=True, fill="x", padx=(0, 5))
        tk.Button(actions, text="CLOSE KEYBOARD", command=root.destroy,
                  bg="#8c3948", fg="white", relief="flat", font=("Segoe UI", 11, "bold"),
                  pady=10).pack(side="left", expand=True, fill="x", padx=(5, 0))
        tk.Label(root, text="Look steadily at any key to select it with gaze dwell.",
                 bg="#101827", fg="#aab7c8", font=("Segoe UI", 10)).pack(pady=(0, 12))

    def add_key(self, parent, label, command, width=5):
        b = tk.Button(parent, text=label, command=command, width=width, bg="#22334a", fg="white",
                      activebackground="#247ba0", activeforeground="white", relief="flat",
                      font=("Segoe UI", 12, "bold"), takefocus=True)
        b.pack(side="left", expand=True, fill="both", padx=3)

    def insert(self, value):
        self.output.insert(tk.INSERT, value)

    def backspace(self):
        pos = self.output.index(tk.INSERT)
        if pos > 0:
            self.output.delete(pos - 1)

    def enter(self):
        self.output.insert(tk.INSERT, "\n")

    def clear(self):
        self.output.delete(0, tk.END)

    def send_to_previous_window(self):
        text = self.output.get()
        if not text:
            return
        try:
            import pyautogui
        except ImportError:
            return
        self.root.iconify()
        self.root.after(450, lambda: self._type_text(pyautogui, text))

    def _type_text(self, pyautogui, text):
        # Restore the application that was active when the virtual keyboard started.
        if _user32 and _previous_hwnd:
            try:
                _user32.ShowWindow(_previous_hwnd, 9)  # SW_RESTORE
                _user32.SetForegroundWindow(_previous_hwnd)
            except Exception:
                pass
        time.sleep(0.25)
        for part in text.split("\n"):
            if part:
                pyautogui.write(part, interval=0.015)
            pyautogui.press("enter")
        self.root.deiconify()

if __name__ == "__main__":
    root = tk.Tk()
    VirtualKeyboard(root)
    root.mainloop()

def main():
    root = tk.Tk()
    VirtualKeyboard(root)
    root.mainloop()
