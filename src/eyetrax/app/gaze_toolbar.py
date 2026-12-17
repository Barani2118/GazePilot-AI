"""Always-on-top gaze toolbar for keyboard-free EyeTrax operation."""
from __future__ import annotations

import queue
import threading
import tkinter as tk


class GazeToolbar:
    """Small topmost toolbar. Gaze hit-testing is done by the tracking loop."""

    BUTTONS = [
        ("LEFT", "left"), ("RIGHT", "right"), ("DOUBLE", "double"),
        ("SCROLL ↑", "scroll_up"), ("SCROLL ↓", "scroll_down"),
        ("DRAG", "drag"), ("TYPE", "type"), ("PAUSE", "pause"),
        ("EXIT", "exit"),
    ]

    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.width = min(1120, screen_width - 24)
        self.height = 76
        self.x = (screen_width - self.width) // 2
        self.y = max(10, screen_height - self.height - 24)
        self.events: queue.Queue[str] = queue.Queue()
        self.commands: queue.Queue[tuple[str, str]] = queue.Queue()
        self.ready = threading.Event()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        self.ready.wait(timeout=5)

    def _run(self):
        root = tk.Tk()
        root.title("GazePilot AI — Gaze Toolbar")
        root.geometry(f"{self.width}x{self.height}+{self.x}+{self.y}")
        root.resizable(False, False)
        root.attributes("-topmost", True)
        root.configure(bg="#0d1726")
        root.overrideredirect(True)
        frame = tk.Frame(root, bg="#0d1726", padx=5, pady=7)
        frame.pack(fill="both", expand=True)
        self._buttons = {}
        for i, (label, action) in enumerate(self.BUTTONS):
            b = tk.Button(frame, text=label, command=lambda a=action: self.events.put(a),
                          bg="#1d3852", fg="white", activebackground="#147d92",
                          activeforeground="white", relief="flat", bd=0,
                          font=("Segoe UI", 9, "bold"), padx=5, pady=9)
            b.grid(row=0, column=i, sticky="nsew", padx=3)
            frame.grid_columnconfigure(i, weight=1, uniform="toolbar")
            self._buttons[action] = b
        self.status = tk.Label(root, text="LOOK AT A BUTTON AND HOLD YOUR GAZE", bg="#0d1726",
                               fg="#8bd5ff", font=("Segoe UI", 8, "bold"))
        self.status.place(relx=0.5, rely=1.0, anchor="s", y=-1)
        self._root = root
        self.ready.set()
        self._poll()
        root.mainloop()

    def _poll(self):
        try:
            while True:
                command, value = self.commands.get_nowait()
                if command == "status":
                    self.status.config(text=value)
                elif command == "pause_label":
                    self._buttons["pause"].config(text=value)
                elif command == "destroy":
                    self._root.destroy()
                    return
                elif command == "exit_mode":
                    if value == "confirm":
                        self._buttons["exit"].config(text="CONFIRM EXIT", bg="#a83245")
                        self.status.config(text="DWELL EXIT AGAIN TO CLOSE · PAUSE TO CANCEL")
                    else:
                        self._buttons["exit"].config(text="EXIT", bg="#1d3852")
        except queue.Empty:
            pass
        self._root.after(80, self._poll)

    def hit_test(self, point: tuple[int, int]) -> str | None:
        x, y = point
        left = self.x + 8
        right = self.x + self.width - 8
        top = self.y + 7
        bottom = self.y + self.height - 8
        if not (left <= x <= right and top <= y <= bottom):
            return None
        cell = (right - left) / len(self.BUTTONS)
        index = int((x - left) / cell)
        if 0 <= index < len(self.BUTTONS):
            return self.BUTTONS[index][1]
        return None

    def status_text(self, value: str):
        self.commands.put(("status", value))

    def pause_label(self, value: str):
        self.commands.put(("pause_label", value))

    def exit_mode(self, value: str):
        self.commands.put(("exit_mode", value))

    def close(self):
        self.commands.put(("status", "EYE CONTROL STOPPED"))
        self.commands.put(("exit_mode", "normal"))
        self.commands.put(("pause_label", "PAUSE"))
        # Close through Tk's event queue without requiring keyboard input.
        self.commands.put(("destroy", ""))
