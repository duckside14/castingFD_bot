@echo off
chcp 65001 >nul

:: 🚀 Скрипт быстрой установки бота "Битва Курьеров" для Windows
:: Автор: MiniMax Agent

echo 🎬 === УСТАНОВКА TELEGRAM-БОТА 'БИТВА КУРЬЕРОВ' ===
echo.

:: Проверка Python
echo 🔍 Проверка Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python не установлен!
    echo 📥 Установите Python 3.8+ с https://python.org
    pause
    exit /b 1
)

echo ✅ Python найден
python --version

:: Проверка pip
echo 🔍 Проверка pip...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ pip не установлен!
    echo 📥 Переустановите Python с включенным pip
    pause
    exit /b 1
)

echo ✅ pip найден

:: Создание виртуального окружения
echo 📦 Создание виртуального окружения...
if not exist "venv" (
    python -m venv venv
    echo ✅ Виртуальное окружение создано
) else (
    echo ✅ Виртуальное окружение уже существует
)

:: Активация виртуального окружения
echo 🔄 Активация виртуального окружения...
call venv\Scripts\activate.bat

:: Обновление pip
echo ⬆️ Обновление pip...
python -m pip install --upgrade pip

:: Установка зависимостей
echo 📦 Установка зависимостей...
pip install -r requirements.txt

:: Копирование файла настроек
if not exist ".env" (
    echo ⚙️ Создание файла настроек...
    copy .env.example .env
    echo ✅ Файл .env создан. Отредактируйте его с вашими настройками!
) else (
    echo ✅ Файл .env уже существует
)

:: Создание папок
echo 📁 Создание папок...
if not exist "media" mkdir media
if not exist "exports" mkdir exports
echo ✅ Папки созданы

:: Проверка приветственного видео
if not exist "media\welcome_video.mp4" (
    echo 📹 ПРЕДУПРЕЖДЕНИЕ: Приветственное видео не найдено!
    echo 💡 Поместите файл welcome_video.mp4 в папку media\
    echo 💡 Или измените путь в config.py
)

echo.
echo 🎉 === УСТАНОВКА ЗАВЕРШЕНА! ===
echo.
echo 📋 СЛЕДУЮЩИЕ ШАГИ:
echo 1️⃣ Отредактируйте файл .env с вашими настройками
echo 2️⃣ Добавьте приветственное видео в папку media\
echo 3️⃣ Запустите бота командой: python run.py
echo.
echo 📖 Подробная инструкция в файле README.md
echo.
echo 🚀 Готов к запуску! Удачи с реалити-шоу!
echo.

pause