from __future__ import annotations
import logging, os, subprocess, threading, time, webbrowser
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
from snapforge import APP_NAME, __version__, PUBLISHER
from snapforge.core.config import Config
from snapforge.core.history import HistoryStore, CaptureRecord
from snapforge.core.paths import LOG_FILE, ensure_dirs
from snapforge.services.capture import CaptureService
from snapforge.services.clipboard import ClipboardService
from snapforge.services.ocr import OCRService
from snapforge.services.qr import QRService
from snapforge.ui.region import RegionSelector
from snapforge.ui.editor import EditorWindow
from snapforge.ui.pin import PinWindow
from snapforge.ui import theme

class SnapForgeApp(tk.Tk):
    def __init__(self):
        super().__init__(); ensure_dirs(); logging.basicConfig(filename=LOG_FILE,level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
        self.config_data=Config.load(); self.history=HistoryStore(self.config_data.history_limit); self.last_image=None; self.last_path=None; self.hotkeys=None
        self.title(f"SnapForge {__version__}"); self.geometry("1180x760"); self.minsize(980,640); self.configure(bg=theme.BG)
        self.protocol("WM_DELETE_WINDOW", self.on_close); self._setup_style(); self._build_shell(); self.show_page("Home"); self.after(300,self._start_hotkeys)
    def _setup_style(self):
        s=ttk.Style(self); 
        try:s.theme_use("clam")
        except:pass
        s.configure("Treeview",background=theme.PANEL,fieldbackground=theme.PANEL,foreground=theme.TEXT,rowheight=30,borderwidth=0)
        s.configure("Treeview.Heading",background=theme.PANEL2,foreground=theme.TEXT,relief="flat")
    def _build_shell(self):
        self.sidebar=tk.Frame(self,bg="#0d1119",width=220);self.sidebar.pack(side="left",fill="y");self.sidebar.pack_propagate(False)
        brand=tk.Frame(self.sidebar,bg="#0d1119");brand.pack(fill="x",padx=18,pady=(22,18));tk.Label(brand,text="SNAP",bg="#0d1119",fg=theme.TEXT,font=("Segoe UI",18,"bold")).pack(side="left");tk.Label(brand,text="FORGE",bg="#0d1119",fg=theme.ACCENT,font=("Segoe UI",18,"bold")).pack(side="left")
        self.nav={}
        for name in ["Home","Capture","History","Text Grabber","Settings","About & Support"]:
            b=tk.Button(self.sidebar,text=name,anchor="w",command=lambda n=name:self.show_page(n),bg="#0d1119",fg=theme.MUTED,activebackground=theme.PANEL2,activeforeground=theme.TEXT,relief="flat",font=("Segoe UI",10,"bold"),padx=18,pady=12);b.pack(fill="x",padx=8,pady=2);self.nav[name]=b
        tk.Label(self.sidebar,text=f"v{__version__}  •  {PUBLISHER}",bg="#0d1119",fg="#586174",font=("Segoe UI",9)).pack(side="bottom",pady=18)
        outer=tk.Frame(self,bg=theme.BG);outer.pack(side="left",fill="both",expand=True)
        top=tk.Frame(outer,bg=theme.BG,height=62);top.pack(fill="x",padx=28,pady=(10,0));top.pack_propagate(False)
        self.title_lbl=tk.Label(top,text="",bg=theme.BG,fg=theme.TEXT,font=("Segoe UI",20,"bold"));self.title_lbl.pack(side="left",pady=13)
        tk.Button(top,text="Capture Region",command=self.capture_region,bg=theme.ACCENT,fg="white",activebackground=theme.ACCENT_HOVER,relief="flat",font=("Segoe UI",10,"bold"),padx=15,pady=8).pack(side="right",pady=10)
        self.content=tk.Frame(outer,bg=theme.BG);self.content.pack(fill="both",expand=True,padx=28,pady=18)
        self.status=tk.Label(outer,text="Ready",anchor="w",bg="#0d1119",fg=theme.MUTED,padx=18,pady=8);self.status.pack(fill="x",side="bottom")
    def _clear(self):
        for w in self.content.winfo_children():w.destroy()
    def show_page(self,name):
        self._clear();self.title_lbl.config(text=name)
        for n,b in self.nav.items():b.config(bg=theme.PANEL2 if n==name else "#0d1119",fg=theme.TEXT if n==name else theme.MUTED)
        getattr(self, "page_"+name.lower().replace(" & ","_").replace(" ","_"))()
    def card(self,parent,title,value,sub=""):
        f=tk.Frame(parent,bg=theme.PANEL,highlightbackground=theme.BORDER,highlightthickness=1);tk.Label(f,text=title,bg=theme.PANEL,fg=theme.MUTED,font=("Segoe UI",9,"bold")).pack(anchor="w",padx=15,pady=(14,4));tk.Label(f,text=value,bg=theme.PANEL,fg=theme.TEXT,font=("Segoe UI",19,"bold")).pack(anchor="w",padx=15);tk.Label(f,text=sub,bg=theme.PANEL,fg=theme.MUTED,font=("Segoe UI",9)).pack(anchor="w",padx=15,pady=(4,14));return f
    def page_home(self):
        records=self.history.load(); row=tk.Frame(self.content,bg=theme.BG);row.pack(fill="x")
        self.card(row,"CAPTURES",str(len(records)),"Saved in history").pack(side="left",fill="x",expand=True,padx=(0,8)); self.card(row,"OCR", "Ready" if OCRService.status()[0] else "Optional", OCRService.status()[1]).pack(side="left",fill="x",expand=True,padx=8); self.card(row,"QR", "Ready" if QRService.status()[0] else "Optional", QRService.status()[1]).pack(side="left",fill="x",expand=True,padx=(8,0))
        box=tk.Frame(self.content,bg=theme.PANEL,highlightbackground=theme.BORDER,highlightthickness=1);box.pack(fill="x",pady=22)
        tk.Label(box,text="Capture anything in seconds",bg=theme.PANEL,fg=theme.TEXT,font=("Segoe UI",17,"bold")).pack(anchor="w",padx=20,pady=(18,4));tk.Label(box,text="Region, fullscreen, open image, text grab, edit, pin, copy or save.",bg=theme.PANEL,fg=theme.MUTED,font=("Segoe UI",10)).pack(anchor="w",padx=20)
        btns=tk.Frame(box,bg=theme.PANEL);btns.pack(fill="x",padx=16,pady=18)
        for t,c in [("Capture Region",self.capture_region),("Fullscreen",self.capture_fullscreen),("Open Image",self.open_image),("Text Grab",self.text_grab_region)]:tk.Button(btns,text=t,command=c,bg=theme.ACCENT if t=="Capture Region" else theme.PANEL2,fg=theme.TEXT,relief="flat",padx=16,pady=10,font=("Segoe UI",10,"bold")).pack(side="left",padx=5)
        if records:
            tk.Label(self.content,text="Recent",bg=theme.BG,fg=theme.TEXT,font=("Segoe UI",13,"bold")).pack(anchor="w",pady=(3,10)); self._history_table(self.content,records[:6])
    def page_capture(self):
        box=tk.Frame(self.content,bg=theme.PANEL);box.pack(fill="x");tk.Label(box,text="Capture modes",bg=theme.PANEL,fg=theme.TEXT,font=("Segoe UI",16,"bold")).pack(anchor="w",padx=20,pady=(18,4));tk.Label(box,text="Choose a mode. After capture you can edit, OCR, pin, copy or save.",bg=theme.PANEL,fg=theme.MUTED).pack(anchor="w",padx=20,pady=(0,14))
        for title,desc,cmd in [("Region Capture","Drag across any part of your screen.",self.capture_region),("Fullscreen Capture","Capture all visible screens.",self.capture_fullscreen),("Open Existing Image","Use SnapForge tools on an existing image.",self.open_image)]:
            r=tk.Frame(box,bg=theme.PANEL2);r.pack(fill="x",padx=16,pady=6);tk.Label(r,text=title,bg=theme.PANEL2,fg=theme.TEXT,font=("Segoe UI",11,"bold")).pack(side="left",padx=14,pady=14);tk.Label(r,text=desc,bg=theme.PANEL2,fg=theme.MUTED).pack(side="left",padx=8);tk.Button(r,text="Open",command=cmd,bg=theme.ACCENT,fg="white",relief="flat",padx=14,pady=7).pack(side="right",padx=12)
    def _history_table(self,parent,items):
        cols=("time","file","size","mode");tree=ttk.Treeview(parent,columns=cols,show="headings",height=min(12,max(3,len(items))))
        for c,w in zip(cols,(150,430,120,120)):tree.heading(c,text=c.title());tree.column(c,width=w,anchor="w")
        for r in items:
            tree.insert("", "end", iid=r.path, values=(r.created_at,Path(r.path).name,f"{r.width}×{r.height}",r.mode))
        tree.pack(fill="both",expand=True);tree.bind("<Double-1>",lambda e:self.open_history_item(tree));return tree
    def page_history(self):
        top=tk.Frame(self.content,bg=theme.BG);top.pack(fill="x",pady=(0,10));q=tk.StringVar();e=tk.Entry(top,textvariable=q,bg=theme.PANEL,fg=theme.TEXT,insertbackground="white",relief="flat",font=("Segoe UI",10));e.pack(side="left",fill="x",expand=True,ipady=9)
        holder=tk.Frame(self.content,bg=theme.BG);holder.pack(fill="both",expand=True)
        def render(*_):
            for w in holder.winfo_children():w.destroy()
            needle=q.get().lower(); rows=[r for r in self.history.load() if needle in Path(r.path).name.lower() or needle in r.ocr_text.lower()]; tree=self._history_table(holder,rows)
            actions=tk.Frame(holder,bg=theme.BG);actions.pack(fill="x",pady=10);tk.Button(actions,text="Open Selected",command=lambda:self.open_history_item(tree),bg=theme.PANEL2,fg=theme.TEXT,relief="flat",padx=12,pady=8).pack(side="left");tk.Button(actions,text="Prune Missing",command=lambda:(self.history.prune_missing(),render()),bg=theme.PANEL2,fg=theme.TEXT,relief="flat",padx=12,pady=8).pack(side="left",padx=8)
        q.trace_add("write",render);render()
    def page_text_grabber(self):
        ok,name=OCRService.status();tk.Label(self.content,text="Screen Text Grabber",bg=theme.BG,fg=theme.TEXT,font=("Segoe UI",17,"bold")).pack(anchor="w");tk.Label(self.content,text="Select a screen region and SnapForge will extract text using the available OCR provider.",bg=theme.BG,fg=theme.MUTED).pack(anchor="w",pady=(4,18));
        status=tk.Frame(self.content,bg=theme.PANEL);status.pack(fill="x");tk.Label(status,text=("OCR READY" if ok else "OCR ENGINE NOT FOUND"),bg=theme.PANEL,fg=theme.SUCCESS if ok else theme.DANGER,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=18,pady=(16,3));tk.Label(status,text=name,bg=theme.PANEL,fg=theme.MUTED).pack(anchor="w",padx=18,pady=(0,14));tk.Button(self.content,text="Grab Text From Screen",command=self.text_grab_region,bg=theme.ACCENT,fg="white",relief="flat",padx=16,pady=10,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=18)
    def page_settings(self):
        c=self.config_data; vars={"capture_dir":tk.StringVar(value=c.capture_dir),"filename_pattern":tk.StringVar(value=c.filename_pattern),"image_format":tk.StringVar(value=c.image_format),"copy_after_capture":tk.BooleanVar(value=c.copy_after_capture),"save_after_capture":tk.BooleanVar(value=c.save_after_capture)}
        box=tk.Frame(self.content,bg=theme.PANEL);box.pack(fill="x")
        def row(label,widget):r=tk.Frame(box,bg=theme.PANEL);r.pack(fill="x",padx=18,pady=8);tk.Label(r,text=label,width=22,anchor="w",bg=theme.PANEL,fg=theme.TEXT).pack(side="left");widget.pack(side="left",fill="x",expand=True)
        ent=tk.Entry(box)
        e1=tk.Entry(box,textvariable=vars["capture_dir"],bg=theme.PANEL2,fg=theme.TEXT,insertbackground="white",relief="flat");row("Capture folder",e1)
        e2=tk.Entry(box,textvariable=vars["filename_pattern"],bg=theme.PANEL2,fg=theme.TEXT,insertbackground="white",relief="flat");row("Filename pattern",e2)
        cb=ttk.Combobox(box,textvariable=vars["image_format"],values=["PNG","JPEG","WEBP"],state="readonly");row("Image format",cb)
        for label,key in [("Copy image after capture","copy_after_capture"),("Save image after capture","save_after_capture")]:tk.Checkbutton(box,text=label,variable=vars[key],bg=theme.PANEL,fg=theme.TEXT,selectcolor=theme.PANEL2,activebackground=theme.PANEL,activeforeground=theme.TEXT).pack(anchor="w",padx=18,pady=6)
        tk.Label(box,text="Hotkeys: Ctrl+Shift+2 region • Ctrl+Shift+3 fullscreen • Ctrl+Shift+T text grab",bg=theme.PANEL,fg=theme.MUTED).pack(anchor="w",padx=18,pady=10)
        def save():
            c.capture_dir=vars["capture_dir"].get().strip();c.filename_pattern=vars["filename_pattern"].get().strip() or "SnapForge_{date}_{time}";c.image_format=vars["image_format"].get();c.copy_after_capture=vars["copy_after_capture"].get();c.save_after_capture=vars["save_after_capture"].get();c.save();messagebox.showinfo("SnapForge","Settings saved.")
        tk.Button(self.content,text="Save Settings",command=save,bg=theme.ACCENT,fg="white",relief="flat",padx=16,pady=9,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=16)
    def page_about_support(self):
        tk.Label(self.content,text="SnapForge",bg=theme.BG,fg=theme.TEXT,font=("Segoe UI",22,"bold")).pack(anchor="w");tk.Label(self.content,text="Screenshot • OCR • Quick Capture",bg=theme.BG,fg=theme.ACCENT,font=("Segoe UI",11,"bold")).pack(anchor="w",pady=(2,16));tk.Label(self.content,text=f"Version {__version__}\nCopyright © 2026 impreseo. All rights reserved.\nProprietary freeware — use is allowed; modification/rebranding/source reuse requires permission.",justify="left",bg=theme.BG,fg=theme.MUTED).pack(anchor="w")
        links=[("GitHub","https://github.com/impreseo"),("Instagram","https://instagram.com/impreseo"),("LinkedIn","https://linkedin.com/in/impreseo"),("Report a Bug","https://github.com/impreseo/SnapForge/issues/new?template=bug.yml"),("Request a Feature","https://github.com/impreseo/SnapForge/issues/new?template=feature.yml")]
        row=tk.Frame(self.content,bg=theme.BG);row.pack(fill="x",pady=22)
        for label,url in links:tk.Button(row,text=label,command=lambda u=url:webbrowser.open(u),bg=theme.PANEL2,fg=theme.TEXT,relief="flat",padx=12,pady=8).pack(side="left",padx=(0,8))
        tk.Label(self.content,text="Discord: impreseo",bg=theme.BG,fg=theme.MUTED).pack(anchor="w")
        tk.Button(self.content,text="Open Log",command=lambda:self.open_path(LOG_FILE),bg=theme.PANEL2,fg=theme.TEXT,relief="flat",padx=12,pady=8).pack(anchor="w",pady=12)
    def capture_region(self):
        try:
            self.withdraw()
            self.after(180, lambda: RegionSelector(self, self._finish_region))
        except Exception as exc:
            self.deiconify()
            logging.exception("Could not start region capture")
            messagebox.showerror("SnapForge", f"Could not start region capture.\n\n{exc}")

    def _finish_region(self, bbox):
        def do_capture():
            try:
                image = CaptureService.region(bbox)
                self._capture_image(image, "Region")
            except Exception as exc:
                self.deiconify()
                logging.exception("Region capture failed")
                messagebox.showerror("SnapForge", f"Region capture failed.\n\n{exc}")
        self.after(180, do_capture)

    def capture_fullscreen(self):
        self.withdraw()
        def do_capture():
            try:
                self._capture_image(CaptureService.fullscreen(), "Fullscreen")
            except Exception as exc:
                self.deiconify()
                logging.exception("Fullscreen capture failed")
                messagebox.showerror("SnapForge", f"Fullscreen capture failed.\n\n{exc}")
        self.after(250, do_capture)
    def _capture_image(self, image, mode):
        self.deiconify()
        self.lift()
        self.last_image = image
        path = None
        save_error = None
        if self.config_data.save_after_capture:
            try:
                path = CaptureService.save(image, self.config_data.capture_dir, self.config_data.filename_pattern, self.config_data.image_format)
                self.last_path = path
                self.history.add(CaptureRecord(str(path), datetime.now().strftime("%Y-%m-%d %H:%M:%S"), image.width, image.height, mode))
            except Exception as exc:
                save_error = exc
                logging.exception("Automatic save failed")
        copied = False
        if self.config_data.copy_after_capture:
            copied = ClipboardService.copy_image(image)
            if not copied:
                logging.warning("Image capture succeeded but clipboard copy was unavailable")
        parts = [f"Captured {image.width}×{image.height}"]
        if path:
            parts.append(path.name)
        elif save_error:
            parts.append("automatic save failed")
        if self.config_data.copy_after_capture and not copied:
            parts.append("clipboard unavailable")
        self.status.config(text=" • ".join(parts))
        self._show_capture_actions(image, path)
        if save_error:
            messagebox.showwarning("SnapForge", f"The screenshot was captured, but automatic saving failed.\n\n{save_error}\n\nYou can still use Save As from the capture window.")
    def _show_capture_actions(self,image,path):
        win=tk.Toplevel(self);win.title("Capture Complete");win.geometry("560x460");win.configure(bg=theme.BG);maxw,maxh=510,300;s=min(1,maxw/image.width,maxh/image.height);preview=image.resize((int(image.width*s),int(image.height*s))) if s<1 else image;tkimg=ImageTk.PhotoImage(preview);lbl=tk.Label(win,image=tkimg,bg=theme.PANEL);lbl.image=tkimg;lbl.pack(padx=20,pady=18)
        row=tk.Frame(win,bg=theme.BG);row.pack()
        actions=[("Edit",lambda:EditorWindow(self,image)),("Copy",lambda:ClipboardService.copy_image(image)),("Pin",lambda:PinWindow(self,image)),("OCR",lambda:self.run_ocr(image,path)),("Save As",lambda:self.save_as(image))]
        for t,c in actions:tk.Button(row,text=t,command=c,bg=theme.ACCENT if t=="Edit" else theme.PANEL2,fg=theme.TEXT,relief="flat",padx=12,pady=8).pack(side="left",padx=4)
    def run_ocr(self,image,path=None):
        result=OCRService.extract(image)
        if result.error:messagebox.showwarning("SnapForge OCR",result.error);return
        if path:self.history.update_ocr(str(path),result.text)
        w=tk.Toplevel(self);w.title("OCR Text");w.geometry("720x500");w.configure(bg=theme.BG);txt=tk.Text(w,bg=theme.PANEL,fg=theme.TEXT,insertbackground="white",wrap="word",relief="flat");txt.pack(fill="both",expand=True,padx=16,pady=16);txt.insert("1.0",result.text);tk.Button(w,text="Copy Text",command=lambda:(self.clipboard_clear(),self.clipboard_append(txt.get("1.0","end-1c"))),bg=theme.ACCENT,fg="white",relief="flat",padx=13,pady=8).pack(pady=(0,16))
    def text_grab_region(self):
        try:
            self.withdraw()
            self.after(180, lambda: RegionSelector(self, self._text_bbox))
        except Exception as exc:
            self.deiconify()
            logging.exception("Could not start text grab")
            messagebox.showerror("SnapForge", f"Could not start Text Grabber.\n\n{exc}")

    def _text_bbox(self, bbox):
        try:
            image = CaptureService.region(bbox)
            self.deiconify()
            self.run_ocr(image)
        except Exception as exc:
            self.deiconify()
            logging.exception("Text grab capture failed")
            messagebox.showerror("SnapForge", f"Text Grabber failed.\n\n{exc}")

    def save_as(self, image):
        p = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG","*.png"),("JPEG","*.jpg;*.jpeg"),("WebP","*.webp")])
        if not p:
            return
        try:
            ext = Path(p).suffix.lower()
            output = image.convert("RGB") if ext in {".jpg", ".jpeg"} else image
            output.save(p)
            self.status.config(text=f"Saved • {Path(p).name}")
        except Exception as exc:
            logging.exception("Save As failed")
            messagebox.showerror("SnapForge", f"Could not save the image.\n\n{exc}")
    def open_image(self):
        p=filedialog.askopenfilename(filetypes=[("Images","*.png *.jpg *.jpeg *.webp *.bmp")]);
        if p:
            image=Image.open(p).copy();self.last_image=image;self.last_path=Path(p);self._show_capture_actions(image,Path(p))
    def open_history_item(self,tree):
        sel=tree.selection();
        if sel:self.open_path(sel[0])
    def open_path(self,path):
        p=Path(path)
        try:
            if os.name=="nt":os.startfile(str(p))
            elif os.name=="posix":subprocess.Popen(["xdg-open",str(p)])
        except Exception as exc:messagebox.showerror("SnapForge",str(exc))
    def _start_hotkeys(self):
        try:
            from pynput import keyboard
            self.hotkeys=keyboard.GlobalHotKeys({'<ctrl>+<shift>+2':lambda:self.after(0,self.capture_region),'<ctrl>+<shift>+3':lambda:self.after(0,self.capture_fullscreen),'<ctrl>+<shift>+t':lambda:self.after(0,self.text_grab_region)})
            self.hotkeys.start();self.status.config(text="Ready • Global hotkeys active")
        except Exception as exc:logging.warning("Hotkeys unavailable: %s",exc);self.status.config(text="Ready • Global hotkeys unavailable")
    def on_close(self):
        try:
            if self.hotkeys:self.hotkeys.stop()
        except:pass
        self.destroy()

def main():
    try:SnapForgeApp().mainloop()
    except Exception:logging.exception("Fatal SnapForge error");raise

if __name__=="__main__":main()
