"""
Конфигурационный файл для Telegram-бота "Битва Курьеров"
"""

import os
from typing import Optional

class Config:
    # Основные настройки бота
    BOT_TOKEN: str = os.getenv('BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')
    
    # ID администраторов (можно указать несколько через запятую)
    ADMIN_IDS: list = [
        int(x.strip()) for x in os.getenv('ADMIN_IDS', '123456789').split(',') if x.strip()
    ]
    
    # Настройки базы данных
    DATABASE_URL: str = os.getenv('DATABASE_URL', 'sqlite:///bot_applications.db')
    
    # Настройки сообщений
    WELCOME_VIDEO_PATH: str = 'media/welcome_video.mp4'
    WELCOME_TEXT: str = """
🎬 <b>ДОБРО ПОЖАЛОВАТЬ В БИТВУ КУРЬЕРОВ!</b>

🏆 100 участников из разных городов России
💰 Призовой фонд: 5 000 000 рублей  
⏰ 30 дней борьбы за звание лучшего курьера

📱 Нажмите "ПОГНАЛИ" и станьте частью истории!
    """
    
    FORM_FIELDS: dict = {
        'full_name': {
            'question': '📝 Введите ваше ФИО:',
            'placeholder': 'Иванов Иван Иванович',
            'required': True
        },
        'age': {
            'question': '🎂 Укажите ваш возраст:',
            'placeholder': '25',
            'required': True
        },
        'phone': {
            'question': '📱 Ваш номер телефона:',
            'placeholder': '+7 (999) 123-45-67',
            'required': True
        },
        'email': {
            'question': '📧 Ваш email:',
            'placeholder': 'example@mail.ru',
            'required': True
        },
        'social_links': {
            'question': '🌐 Ссылки на соц.сети (при наличии):',
            'placeholder': 'https://instagram.com/username',
            'required': False
        },
        'motivation': {
            'question': '💭 Почему участвовать должны именно ВЫ?',
            'placeholder': 'Расскажите о своей мотивации...',
            'required': True
        }
    }
    
    SUCCESS_MESSAGE: str = """
✅ <b>СПАСИБО ЗА ЗАЯВКУ!</b>

Мы получили вашу анкету и свяжемся с вами в ближайшее время!

🎯 Следите за обновлениями в наших соцсетях:
• @battle_couriers (официальный канал)
• @couriers_battle (новости проекта)

🏆 Удачи в Битве Курьеров!
    """
    
    # Настройки валидации
    VALIDATION_RULES: dict = {
        'age': {'min': 18, 'max': 35},
        'phone_pattern': r'^\+?7?\s?\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}$',
        'email_pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    }

# Создаем экземпляр конфигурации
config = Config()