@echo off
setlocal
cd /d "%~dp0\.."
set VERSION=1.0.0
if not exist .venv py -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements-build.txt
pip install -e .
pytest -q
if errorlevel 1 exit /b 1
pyinstaller --noconfirm --clean --windowed --name SnapForge --icon assets\snapforge.ico --paths src --collect-submodules pynput --collect-all rapidocr_onnxruntime --collect-all onnxruntime --collect-all cv2 --version-file installer\version_info.txt run.py
if errorlevel 1 exit /b 1
if not exist release mkdir release
copy /Y dist\SnapForge\SnapForge.exe release\SnapForge.exe >nul
set ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe
if not exist "%ISCC%" set ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe
if exist "%ISCC%" (
  "%ISCC%" installer\SnapForge.iss
) else (
  echo Inno Setup 6 was not found. EXE build is ready in dist\SnapForge.
)
endlocal
