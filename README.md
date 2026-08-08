# SnapForge 1.1.0 Final Stable

SnapForge is a Windows screenshot, annotation, OCR, and quick-capture utility by **impreseo**.

This release is stability-focused. It fixes the packaging and capture issues found in v1.0.0 and keeps the project intentionally lean.

## Main features

- Region capture
- Fullscreen / multi-monitor capture
- Global capture hotkeys
- Automatic save and clipboard copy
- PNG, JPEG, and WebP output
- Screenshot history and search
- Open existing images
- Crop, blur, rectangle, arrow, undo, and Save As
- Always-on-top pinned captures
- Offline OCR in the official Windows build
- Screen Text Grabber
- QR detection support in the official Windows build
- Configurable capture folder and filename pattern
- Local settings, history, and diagnostic log
- Bug report / feature request / support links

## Stability fixes in 1.1.0

- Fixed the release packaging mistake that could leave users with only the PyInstaller launcher EXE and not its required runtime files.
- The installer now always packages the complete `dist\\SnapForge` runtime directory.
- Region selection no longer schedules callbacks on an already-destroyed Tk window.
- Escape/cancel cleanly restores the main SnapForge window.
- Windows multi-monitor region overlay uses virtual-screen bounds when available.
- Windows image clipboard handling now uses 64-bit-safe ctypes signatures and retries a temporarily busy clipboard.
- Capture success is no longer lost when automatic saving fails; users can still use Save As.
- Clipboard failure no longer crashes a successful capture.
- JPEG saving now safely converts RGBA editor images to RGB.
- Capture/fullscreen/text-grab errors are logged and shown as readable dialogs instead of terminating the app.

## End-user installation

The normal release file is:

`SnapForge-Setup-1.1.0.exe`

Run Setup, optionally create a desktop shortcut, install, and launch SnapForge. Python is not required on the end user's PC.

## Building the installer on Windows

Requirements for the developer machine:

- Windows 10/11 x64
- Python 3.11+
- Inno Setup 6 (for the final Setup EXE)

Run:

```bat
scripts\build.bat
```

The script creates an isolated environment, installs build dependencies, runs the test suite, builds the complete PyInstaller runtime, and packages it with Inno Setup.

**Important:** SnapForge uses a PyInstaller **one-folder** runtime. Never distribute `dist\SnapForge\SnapForge.exe` by itself. The EXE requires the runtime files beside it. Prefer sharing only `release\SnapForge-Setup-1.1.0.exe`.

## Source run

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -e .
python run.py
```

The source build intentionally treats OCR/QR as optional. The official Windows build script bundles their providers.

## Data locations

SnapForge stores local app data under `%LOCALAPPDATA%\SnapForge` and screenshots under `Pictures\SnapForge` by default. These locations can be changed in Settings where applicable.

## Support

- GitHub: `impreseo`
- Instagram: `impreseo`
- LinkedIn: `impreseo`
- Discord: `impreseo`

Use the in-app **About & Support** page for bug reports and feature requests.

## License

**SnapForge Proprietary Freeware License v1.0**  
Copyright © 2026 impreseo. All rights reserved.

The official unmodified software may be used under the included license. Modification, source reuse, rebranding, resale, and redistribution of modified versions require written permission from impreseo. Third-party components retain their own licenses; see `THIRD_PARTY_NOTICES.md`.
