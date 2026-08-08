from __future__ import annotations
import tkinter as tk

class RegionSelector(tk.Toplevel):
    """Fullscreen region selector that safely restores the parent on cancel."""
    def __init__(self, master, callback):
        super().__init__(master)
        self.master = master
        self.callback = callback
        self.start = None
        self.rect = None
        self._finished = False
        self.overrideredirect(True)
        try:
            sx, sy, sw, sh = self._virtual_screen_bounds()
            xoff = f"+{sx}" if sx >= 0 else str(sx)
            yoff = f"+{sy}" if sy >= 0 else str(sy)
            self.geometry(f"{sw}x{sh}{xoff}{yoff}")
        except Exception:
            self.attributes("-fullscreen", True)
        self.attributes("-alpha", 0.30)
        self.attributes("-topmost", True)
        self.configure(bg="black")
        self.canvas = tk.Canvas(self, bg="black", highlightthickness=0, cursor="cross")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self.down)
        self.canvas.bind("<B1-Motion>", self.drag)
        self.canvas.bind("<ButtonRelease-1>", self.up)
        self.bind("<Escape>", self.cancel)
        self.focus_force()
        self.grab_set()


    def _virtual_screen_bounds(self):
        try:
            import os, ctypes
            if os.name == "nt":
                user32 = ctypes.windll.user32
                # SM_X/Y/CX/CYVIRTUALSCREEN
                return (
                    user32.GetSystemMetrics(76),
                    user32.GetSystemMetrics(77),
                    user32.GetSystemMetrics(78),
                    user32.GetSystemMetrics(79),
                )
        except Exception:
            pass
        return (
            self.winfo_vrootx(),
            self.winfo_vrooty(),
            self.winfo_vrootwidth() or self.winfo_screenwidth(),
            self.winfo_vrootheight() or self.winfo_screenheight(),
        )

    def down(self, e):
        self.start = (e.x_root, e.y_root)
        self.rect = self.canvas.create_rectangle(e.x, e.y, e.x, e.y, outline="white", width=2)

    def drag(self, e):
        if self.start and self.rect:
            sx, sy = self.start
            self.canvas.coords(self.rect, sx - self.winfo_rootx(), sy - self.winfo_rooty(), e.x, e.y)

    def up(self, e):
        if self._finished:
            return
        if not self.start:
            self.cancel()
            return
        sx, sy = self.start
        ex, ey = e.x_root, e.y_root
        bbox = (min(sx, ex), min(sy, ey), max(sx, ex), max(sy, ey))
        self._finished = True
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()
        # Schedule on the surviving root, never on this destroyed Toplevel.
        self.master.after(120, lambda: self.callback(bbox))

    def cancel(self, _event=None):
        if self._finished:
            return
        self._finished = True
        try:
            self.grab_release()
        except Exception:
            pass
        self.destroy()
        try:
            self.master.deiconify()
            self.master.lift()
        except Exception:
            pass
