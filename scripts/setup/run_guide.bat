@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
set PYTHONUTF8=1

:: Script hướng dẫn chạy AlphaGenerator

:menu
cls
echo ===================================
echo    HUONG DAN CHAY ALPHAGENERATOR
echo ===================================
echo.
echo  1. Kiem tra moi truong va bien moi truong
echo  2. Chay watchdog (tu dong hoa toan bo quy trinh: git pull, PDF, chien luoc, mo phong)
echo  3. Chay xu ly PDF nghien cuu (yeu cau API keys)
echo  4. Chay xu ly chien luoc giao dich (yeu cau API keys)
echo  5. Chay gui den mo phong
echo  6. Chay kiem tra cai tien (logging, retry, cache, ...)
echo  7. Chay vi du xu ly cai tien
echo  8. Kiem tra ket noi API (Groq, DeepInfra, OpenRouter)
echo  9. Xem huong dan chi tiet
echo  0. Thoat
echo.
echo ===================================
echo.

set /p choice=Nhap lua chon cua ban: 

if "%choice%"=="1" goto check
if "%choice%"=="2" goto watchdog
if "%choice%"=="3" goto research
if "%choice%"=="4" goto strategies
if "%choice%"=="5" goto simulation
if "%choice%"=="6" goto test
if "%choice%"=="7" goto example
if "%choice%"=="8" goto connection
if "%choice%"=="9" goto help
if "%choice%"=="0" goto end

echo Lua chon khong hop le. Vui long thu lai.
timeout /t 2 >nul
goto menu

:check
cls
echo Dang kiem tra moi truong...
python run_guide.py check
echo.
echo Nhan phim bat ky de quay lai menu...
pause >nul
goto menu

:watchdog
cls
echo Dang chay watchdog (tu dong hoa toan bo quy trinh)...
python run_guide.py watchdog
echo.
echo Nhan phim bat ky de quay lai menu...
pause >nul
goto menu

:research
cls
echo Dang chay xu ly PDF nghien cuu...
python run_guide.py research
echo.
echo Nhan phim bat ky de quay lai menu...
pause >nul
goto menu

:strategies
cls
echo Dang chay xu ly chien luoc giao dich...
python run_guide.py strategies
echo.
echo Nhan phim bat ky de quay lai menu...
pause >nul
goto menu

:simulation
cls
echo Dang chay gui den mo phong...
python run_guide.py simulation
echo.
echo Nhan phim bat ky de quay lai menu...
pause >nul
goto menu

:test
cls
echo Dang chay kiem tra cai tien...
python run_guide.py test
echo.
echo Nhan phim bat ky de quay lai menu...
pause >nul
goto menu

:example
cls
echo Dang chay vi du xu ly cai tien...
python run_guide.py example
echo.
echo Nhan phim bat ky de quay lai menu...
pause >nul
goto menu

:connection
cls
echo Dang chay kiem tra ket noi API...
python run_guide.py connection
echo.
echo Nhan phim bat ky de quay lai menu...
pause >nul
goto menu

:help
cls
echo Dang hien thi huong dan...
python run_guide.py help
echo.
echo Nhan phim bat ky de quay lai menu...
pause >nul
goto menu

:end
echo Cam on ban da su dung AlphaGenerator!
timeout /t 2 >nul
exit