# SnapForge

**Screenshot • OCR • Quick Capture for Windows**

SnapForge is a fast Windows screenshot utility by **impreseo**. Capture a region or your full desktop, immediately copy/save it, annotate it, blur sensitive details, pin it above other windows, search capture history, and optionally extract text or QR data.

> [!NOTE]
> **Version 1.0.0 Notice**: This is an initial release (v1) and may contain minor errors or bugs. An updated version with bug fixes and enhancements (v2) will be built and uploaded in a future release.

## Highlights

- Region capture and all-screen capture
- Global shortcuts: `Ctrl+Shift+2`, `Ctrl+Shift+3`, `Ctrl+Shift+T`
- Automatic clipboard copy and/or file save
- Capture history with filename + OCR-text search
- Editor: crop, blur, rectangle, arrow, undo, Save As
- Pin captures always-on-top
- OCR provider detection with safe fallback
- Optional QR decoding provider
- PNG / JPEG / WebP output
- Collision-safe filenames
- Local-only settings and history
- No account, cloud upload, ads, or analytics
- Bug report, feature request, GitHub, Instagram, LinkedIn, and Discord support links

## Install for normal users

The public release should be distributed as:

`SnapForge-Setup-1.0.0.exe`

The installer bundles Python and application dependencies. End users do not need Python or pip.

## Build the Windows installer

On Windows, clone/extract the repository and run:

```bat
scripts\build.bat
```

The script runs tests, builds `SnapForge.exe` with PyInstaller, and builds the Setup EXE when Inno Setup 6 is installed.

## Run from source

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -U pip
.venv\Scripts\pip install -e .
.venv\Scripts\python run.py
```

Optional offline OCR for source development:

```powershell
.venv\Scripts\pip install -e ".[ocr]"
```

The official Windows build installs and bundles the offline OCR component, so end users do not need Tesseract or a cloud OCR account. Source-only minimal installs remain usable when OCR is absent.

Optional QR support:

```powershell
.venv\Scripts\pip install -e ".[qr]"
```

## Privacy

Captures, settings, OCR text, and history remain on the local PC unless the user explicitly shares a file using another application. SnapForge does not include analytics or a cloud backend.

## License

SnapForge is **proprietary freeware**, not open source. Official unmodified copies may be used under the included `LICENSE`; modification, rebranding, resale, modified redistribution, and source reuse require written permission from **impreseo**.

## Contact

- GitHub: `impreseo`
- Instagram: `impreseo`
- LinkedIn: `impreseo`
- Discord: `impreseo`

Copyright © 2026 impreseo. All rights reserved.
