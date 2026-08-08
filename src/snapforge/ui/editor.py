from __future__ import annotations
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from PIL import Image, ImageTk, ImageDraw, ImageFilter
from snapforge.ui import theme

class EditorWindow(tk.Toplevel):
    def __init__(self, master, image: Image.Image, on_save=None):
        super().__init__(master); self.title("SnapForge Editor"); self.geometry("1100x760"); self.configure(bg=theme.BG)
        self.image=image.convert("RGBA"); self.undo=[]; self.on_save=on_save; self.tool="arrow"; self.start=None; self.preview=None
        self._build(); self._render()
    def _build(self):
        bar=tk.Frame(self,bg=theme.PANEL,pady=8); bar.pack(fill="x")
        for label,cmd in [("Arrow",lambda:self.set_tool("arrow")),("Rectangle",lambda:self.set_tool("rect")),("Blur",lambda:self.set_tool("blur")),("Crop",lambda:self.set_tool("crop")),("Undo",self.do_undo),("Save As",self.save_as)]:
            tk.Button(bar,text=label,command=cmd,bg=theme.PANEL2,fg=theme.TEXT,relief="flat",padx=12,pady=7).pack(side="left",padx=4)
        self.canvas=tk.Canvas(self,bg="#090b10",highlightthickness=0); self.canvas.pack(fill="both",expand=True,padx=12,pady=12)
        self.canvas.bind("<ButtonPress-1>",self.down); self.canvas.bind("<ButtonRelease-1>",self.up); self.canvas.bind("<B1-Motion>",self.drag)
    def set_tool(self,t): self.tool=t
    def _scale(self):
        w=max(100,self.canvas.winfo_width()-24); h=max(100,self.canvas.winfo_height()-24); iw,ih=self.image.size; s=min(1.0,w/iw,h/ih); return s
    def _render(self):
        self.update_idletasks(); s=self._scale(); size=(max(1,int(self.image.width*s)),max(1,int(self.image.height*s))); self.display=self.image.resize(size,Image.LANCZOS); self.tkimg=ImageTk.PhotoImage(self.display)
        self.canvas.delete("all"); self.ox=(self.canvas.winfo_width()-size[0])//2; self.oy=(self.canvas.winfo_height()-size[1])//2; self.canvas.create_image(self.ox,self.oy,image=self.tkimg,anchor="nw")
    def _imgxy(self,x,y): s=self._scale(); return int((x-self.ox)/s),int((y-self.oy)/s)
    def down(self,e): self.start=(e.x,e.y); self.preview=None
    def drag(self,e):
        if not self.start:return
        if self.preview:self.canvas.delete(self.preview)
        x0,y0=self.start; color="#ff4d6d" if self.tool!="crop" else "white"; self.preview=self.canvas.create_rectangle(x0,y0,e.x,e.y,outline=color,width=2,dash=(5,3))
    def up(self,e):
        if not self.start:return
        p0=self._imgxy(*self.start); p1=self._imgxy(e.x,e.y); x0,y0=min(p0[0],p1[0]),min(p0[1],p1[1]); x1,y1=max(p0[0],p1[0]),max(p0[1],p1[1])
        x0=max(0,x0);y0=max(0,y0);x1=min(self.image.width,x1);y1=min(self.image.height,y1)
        if x1-x0<3 or y1-y0<3:
            self.start=None
            if self.preview:
                self.canvas.delete(self.preview)
                self.preview=None
            return
        self.undo.append(self.image.copy())
        if self.tool=="crop": self.image=self.image.crop((x0,y0,x1,y1))
        elif self.tool=="blur":
            region=self.image.crop((x0,y0,x1,y1)).filter(ImageFilter.GaussianBlur(14)); self.image.paste(region,(x0,y0))
        else:
            d=ImageDraw.Draw(self.image); width=max(3,self.image.width//350)
            if self.tool=="rect": d.rectangle((x0,y0,x1,y1),outline="#ff4d6d",width=width)
            else:
                d.line((p0[0],p0[1],p1[0],p1[1]),fill="#ff4d6d",width=width)
                import math; ang=math.atan2(p1[1]-p0[1],p1[0]-p0[0]); L=max(12,width*5)
                for a in (ang+2.55,ang-2.55): d.line((p1[0],p1[1],p1[0]+L*math.cos(a),p1[1]+L*math.sin(a)),fill="#ff4d6d",width=width)
        self.start=None
        self.preview=None
        self._render()
    def do_undo(self):
        if self.undo:self.image=self.undo.pop();self._render()
    def save_as(self):
        p=filedialog.asksaveasfilename(defaultextension=".png",filetypes=[("PNG","*.png"),("JPEG","*.jpg"),("WebP","*.webp")])
        if p:
            try:
                img=self.image.convert("RGB") if p.lower().endswith((".jpg",".jpeg")) else self.image
                img.save(p)
                messagebox.showinfo("SnapForge","Saved successfully.")
                if self.on_save:self.on_save(p)
            except Exception as exc:
                messagebox.showerror("SnapForge", f"Could not save the edited image.\n\n{exc}")
