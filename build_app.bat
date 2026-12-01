@echo off
setlocal enabledelayedexpansion
title thomo.ART tA-Translator - Build & Version Bump
chcp 65001 >nul
cd /d "%~dp0"

echo ============================================================
echo   thomo.ART tA-Translator - Backup, Version Bump (+0.1) & EXE Build
echo ============================================================
echo.

echo [1/4] Backup anlegen...
python backup.py pre_build
if errorlevel 1 (
    echo [FEHLER] Backup fehlgeschlagen!
    if /i not "%~1"=="--nopause" pause
    exit /b 1
)

echo.
echo [2/4] Versionsnummer um 0.1 erhoehen...
python bump_version.py --bump
if errorlevel 1 (
    echo [FEHLER] Versions-Bump fehlgeschlagen!
    if /i not "%~1"=="--nopause" pause
    exit /b 1
)

echo.
echo [3/4] Pruefe Python-Dateien...
python -m py_compile server.py translator.py win_input.py popup.py updater.py backup.py bump_version.py
if errorlevel 1 (
    echo [FEHLER] Syntax-Fehler in Python-Dateien!
    if /i not "%~1"=="--nopause" pause
    exit /b 1
)

echo.
echo [4/4] Baue dist\tA-Translator.exe mit PyInstaller...
python -m PyInstaller --clean --noconfirm tA-Translator.spec
if errorlevel 1 (
    echo [FEHLER] PyInstaller-Build fehlgeschlagen!
    if /i not "%~1"=="--nopause" pause
    exit /b 1
)

set /p APP_VER=<version.txt
set "APP_VER=%APP_VER: =%"
if exist "dist\tA-Translator_v*.exe" del /f /q "dist\tA-Translator_v*.exe"
copy /y "dist\tA-Translator.exe" "dist\tA-Translator_v%APP_VER%.exe" >nul

echo.
echo ============================================================
echo   Fertig! Neue EXEs liegen unter:
echo   - dist\tA-Translator.exe
echo   - dist\tA-Translator_v%APP_VER%.exe
echo ============================================================
if /i not "%~1"=="--nopause" pause
