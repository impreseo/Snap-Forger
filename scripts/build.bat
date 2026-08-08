@echo off
setlocal EnableExtensions
cd /d "%~dp0\.."
set VERSION=1.1.0

echo [1/5] Creating isolated build environment...
if not exist .venv (
  where py >nul 2>nul && (py -3.11 -m venv .venv || py -m venv .venv) || python -m venv .venv
)
if not exist .venv\Scripts\python.exe (
  echo ERROR: Could not create the build environment.
  exit /b 1
)
call .venv\Scripts\activate.bat

echo [2/5] Installing build dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements-build.txt
if errorlevel 1 exit /b 1
python -m pip install -e .
if errorlevel 1 exit /b 1

echo [3/5] Running tests...
python -m pytest -q
if errorlevel 1 exit /b 1

echo [4/5] Building the complete Windows runtime...
python -m PyInstaller --noconfirm --clean --windowed --name SnapForge --icon assets\snapforge.ico --paths src ^
  --collect-submodules pynput ^
  --collect-all rapidocr_onnxruntime ^
  --collect-all onnxruntime ^
  --collect-all cv2 ^
  --version-file installer\version_info.txt run.py
if errorlevel 1 exit /b 1

rem IMPORTANT: SnapForge is an ONEDIR build. Do not copy SnapForge.exe by itself;
rem it requires the runtime files in dist\SnapForge beside it.
if exist release rmdir /s /q release
mkdir release

echo [5/5] Building installer...
set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
if exist "%ISCC%" (
  "%ISCC%" installer\SnapForge.iss
  if errorlevel 1 exit /b 1
  echo.
  echo SUCCESS: release\SnapForge-Setup-%VERSION%.exe
) else (
  echo.
  echo Inno Setup 6 is not installed.
  echo The complete portable runtime is ready in: dist\SnapForge\
  echo Do NOT share only dist\SnapForge\SnapForge.exe.
  echo Install Inno Setup 6, then rerun scripts\build.bat to create Setup.exe.
)
endlocal
