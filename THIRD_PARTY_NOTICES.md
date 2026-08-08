# Third-Party Notices

SnapForge may bundle third-party Python packages in compiled releases. Those packages remain licensed by their respective copyright holders.

Runtime dependencies currently include Pillow and pynput. Full Windows builds also include RapidOCR/ONNX Runtime, NumPy, and OpenCV for offline OCR and QR detection. Build tooling may include PyInstaller. Their licenses apply to those components only and do not grant rights to original SnapForge source code.

When preparing a public binary release, preserve all notices required by the exact dependency versions included in that build.
