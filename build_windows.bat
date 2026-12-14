@echo off
setlocal
cd /d "%~dp0"

python -m pip install -r requirements.txt
if errorlevel 1 goto :error

python -m PyInstaller --noconfirm --clean --windowed --name "C++ Learning Studio" ^
  --add-data "app\data;app\data" ^
  --add-data "app\assets;app\assets" ^
  main.py
if errorlevel 1 goto :error

echo.
echo Build tayyor: dist\C++ Learning Studio\C++ Learning Studio.exe
pause
exit /b 0

:error
echo Build xatosi yuz berdi. Yuqoridagi xabarlarni tekshiring.
pause
exit /b 1
