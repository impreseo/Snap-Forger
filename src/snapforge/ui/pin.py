from __future__ import annotations
import tkinter as tk
from PIL import ImageTk

class PinWindow(tk.Toplevel):
    def __init__(self, master, image):
        super().__init__(master); self.title("Pinned Capture"); self.attributes("-topmost",True); self.configure(bg="black")
        maxw,maxh=700,500; s=min(1,maxw/image.width,maxh/image.height); im=image.resize((int(image.width*s),int(image.height*s))) if s<1 else image
        self.tkimg=ImageTk.PhotoImage(im); tk.Label(self,image=self.tkimg,bg="black").pack(); self.bind("<Escape>",lambda e:self.destroy())
