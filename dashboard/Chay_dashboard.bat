@echo off
setlocal
cd /d "%~dp0"
title BUS520 Nhom 01 - Dashboard
set "PYTHONDONTWRITEBYTECODE=1"

echo ============================================================
echo   BUS520 Nhom 01 - Dashboard danh muc
echo   Lan dau mat 1-3 phut de tu cai Python va thu vien (can mang).
echo   Cac lan sau mo ngay. Giu cua so nay mo trong luc dung.
echo ============================================================

set "UV="
where uv >nul 2>&1 && set "UV=uv"
if not defined UV if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV=%USERPROFILE%\.local\bin\uv.exe"
if defined UV goto :run

echo.
echo May chua co cong cu "uv" (Astral) de tu cai Python va thu vien.
choice /C YN /T 15 /D Y /M "Cai uv ngay (tu dong chon Y sau 15 giay)"
if errorlevel 2 goto :manual
powershell -NoProfile -ExecutionPolicy ByPass -Command "irm https://astral.sh/uv/install.ps1 | iex"
set "UV=%USERPROFILE%\.local\bin\uv.exe"
if not exist "%UV%" goto :fail

:run
echo Dang chuan bi va khoi dong dashboard, trinh duyet se tu mo...
"%UV%" run --no-project --python 3.12 --with-requirements requirements.txt python run_dashboard.py
if errorlevel 1 goto :fail
exit /b 0

:manual
echo Cach khac: cai Python tai https://www.python.org/downloads/ (tick "Add python.exe to PATH"),
echo roi mo cua so lenh tai thu muc nay va go:
echo     pip install -r requirements.txt
echo     python run_dashboard.py
pause
exit /b 1

:fail
echo.
echo Co loi. Chup man hinh cua so nay gui cho nhom.
pause
exit /b 1
