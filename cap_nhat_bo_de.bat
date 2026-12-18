@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ============================================================
echo   CAP NHAT DU LIEU CAU HOI, TAI LIEU HOC ^& GIAI THICH AI
echo ============================================================
echo.
set "PY_EXE=C:\Users\Admin\AppData\Local\Programs\Python\Python313\python.exe"
if not exist "%PY_EXE%" (
  set "PY_EXE=python"
)
"%PY_EXE%" "%~dp0scripts\sync_data.py"
if errorlevel 1 (
  echo.
  echo [LOI] Qua trinh dong bo du lieu gap su co. Vui long kiem tra thong bao o tren.
  pause
  exit /b 1
)
echo.
"%PY_EXE%" "%~dp0scripts\enrich_explanations.py"
echo.
if errorlevel 1 (
  echo [LOI] Qua trinh tao giai thich AI gap su co.
) else (
  echo [OK] Da cap nhat xong! Xem chi tiet tai scripts\import_report.txt
  echo      Hay nhan F5 / tai lai trinh duyet de thay du lieu moi.
)
echo.
pause
