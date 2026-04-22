@echo off
chcp 65001 >nul 2>&1
cd /d "%~dp0"

:menu
cls
echo ====================================
echo   FinClaw Wealth Assistant
echo ====================================
echo.
echo   1. Start Profile Assessment (start)
echo   2. Multi-Agent Analysis (plan)
echo   3. Daily News Push (push)
echo   4. List Saved Profiles (list-profiles)
echo   5. Run Tests
echo   0. Exit
echo.
set /p choice="Select option (0-5): "

if "%choice%"=="1" goto start
if "%choice%"=="2" goto plan
if "%choice%"=="3" goto push
if "%choice%"=="4" goto list
if "%choice%"=="5" goto test
if "%choice%"=="0" goto end
goto menu

:start
echo.
echo Starting profile assessment...
python -m src.cli.main start
echo.
pause
goto menu

:plan
echo.
echo Starting multi-agent analysis...
python -m src.cli.main plan
echo.
pause
goto menu

:push
echo.
echo Starting daily news push...
python -m src.cli.main push
echo.
pause
goto menu

:list
echo.
python -m src.cli.main list-profiles
echo.
pause
goto menu

:test
echo.
echo Running tests...
python -m pytest test/ -v
echo.
pause
goto menu

:end
cls
echo Goodbye!
timeout /t 2 >nul
