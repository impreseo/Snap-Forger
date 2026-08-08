from __future__ import annotations
import tkinter as tk

class RegionSelector(tk.Toplevel):
    def __init__(self, master, callback):
        super().__init__(master); self.callback = callback; self.start = None; self.rect = None
        self.attributes("-fullscreen", True); self.attributes("-alpha", 0.28); self.attributes("-topmost", True)
        self.configure(bg="black"); self.canvas = tk.Canvas(self, bg="black", highlightthickness=0, cursor="cross")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<ButtonPress-1>", self.down); self.canvas.bind("<B1-Motion>", self.drag); self.canvas.bind("<ButtonRelease-1>", self.up)
        self.bind("<Escape>", lambda e: self.destroy())
    def down(self,e): self.start=(e.x_root,e.y_root); self.rect=self.canvas.create_rectangle(e.x,e.y,e.x,e.y,outline="white",width=2)
    def drag(self,e):
        if self.start and self.rect:
            sx,sy=self.start; self.canvas.coords(self.rect,sx-self.winfo_rootx(),sy-self.winfo_rooty(),e.x,e.y)
    def up(self,e):
        if not self.start: self.destroy(); return
        sx,sy=self.start; ex,ey=e.x_root,e.y_root; bbox=(min(sx,ex),min(sy,ey),max(sx,ex),max(sy,ey))
        self.destroy(); self.after(120, lambda: self.callback(bbox))
