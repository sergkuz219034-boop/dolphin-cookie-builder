@echo off
chcp 65001 >nul
title Dolphin Cookie Builder

echo.
echo ========================================
echo  Dolphin Anty - Cookie Builder
echo ========================================
echo.
echo  Нагуливает cookies на сайтах
echo  чтобы профиль выглядел реальным
echo.
echo ========================================
echo.

REM Проверяем Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Python не найден!
    echo Установите Python: https://python.org
    pause
    exit /b 1
)

REM Проверяем зависимости
python -c "import playwright" >nul 2>&1
if errorlevel 1 (
    echo [!] Устанавливаю playwright...
    pip install playwright
    python -m playwright install chromium
    echo.
)

python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo [!] Устанавливаю requests...
    pip install requests
    echo.
)

REM Проверяем конфиг
if not exist cookies.json (
    echo [ОШИБКА] Файл cookies.json не найден!
    pause
    exit /b 1
)

echo [Запуск] Нагуливаю cookies...
echo.

python cookie_builder.py

echo.
echo ========================================
echo.
pause
