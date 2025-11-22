#!/bin/bash

# 🚀 Скрипт быстрой установки бота "Битва Курьеров"
# Автор: MiniMax Agent

echo "🎬 === УСТАНОВКА TELEGRAM-БОТА 'БИТВА КУРЬЕРОВ' ==="
echo ""

# Проверка Python
echo "🔍 Проверка Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не установлен!"
    echo "📥 Установите Python 3.8+ с https://python.org"
    exit 1
fi

echo "✅ Python $(python3 --version) найден"

# Проверка pip
echo "🔍 Проверка pip..."
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 не установлен!"
    echo "📥 Установите pip3 для вашей системы"
    exit 1
fi

echo "✅ pip3 найден"

# Создание виртуального окружения
echo "📦 Создание виртуального окружения..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Виртуальное окружение создано"
else
    echo "✅ Виртуальное окружение уже существует"
fi

# Активация виртуального окружения
echo "🔄 Активация виртуального окружения..."
source venv/bin/activate

# Обновление pip
echo "⬆️ Обновление pip..."
pip install --upgrade pip

# Установка зависимостей
echo "📦 Установка зависимостей..."
pip install -r requirements.txt

# Копирование файла настроек
if [ ! -f ".env" ]; then
    echo "⚙️ Создание файла настроек..."
    cp .env.example .env
    echo "✅ Файл .env создан. Отредактируйте его с вашими настройками!"
else
    echo "✅ Файл .env уже существует"
fi

# Создание папок
echo "📁 Создание папок..."
mkdir -p media
mkdir -p exports
echo "✅ Папки созданы"

# Проверка приветственного видео
if [ ! -f "media/welcome_video.mp4" ]; then
    echo "📹 ПРЕДУПРЕЖДЕНИЕ: Приветственное видео не найдено!"
    echo "💡 Поместите файл welcome_video.mp4 в папку media/"
    echo "💡 Или измените путь в config.py"
fi

echo ""
echo "🎉 === УСТАНОВКА ЗАВЕРШЕНА! ==="
echo ""
echo "📋 СЛЕДУЮЩИЕ ШАГИ:"
echo "1️⃣ Отредактируйте файл .env с вашими настройками"
echo "2️⃣ Добавьте приветственное видео в папку media/"
echo "3️⃣ Запустите бота командой: python3 run.py"
echo ""
echo "📖 Подробная инструкция в файле README.md"
echo ""
echo "🚀 Готов к запуску! Удачи с реалити-шоу!"