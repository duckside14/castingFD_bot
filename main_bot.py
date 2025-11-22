"""
Основной файл Telegram-бота "Битва Курьеров"
"""

import asyncio
import logging
import os
from typing import Dict, Any
from datetime import datetime
import re

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Video
from telegram.ext import (
    Application, 
    CommandHandler, 
    MessageHandler, 
    CallbackQueryHandler,
    ContextTypes,
    ConversationHandler,
    filters
)

from config import config
from database import DatabaseManager, Application as ApplicationModel

# Состояния для ConversationHandler
(FULL_NAME, AGE, PHONE, EMAIL, SOCIAL_LINKS, MOTIVATION) = range(6)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация базы данных
db_manager = DatabaseManager(config.DATABASE_URL)

class BotStates:
    """Класс для управления состояниями бота"""
    
    def __init__(self):
        self.user_data: Dict[int, Dict[str, Any]] = {}
    
    def get_user_data(self, user_id: int) -> Dict[str, Any]:
        if user_id not in self.user_data:
            self.user_data[user_id] = {}
        return self.user_data[user_id]
    
    def clear_user_data(self, user_id: int):
        if user_id in self.user_data:
            del self.user_data[user_id]

bot_states = BotStates()

class ApplicationForm:
    """Класс для работы с формой заявки"""
    
    @staticmethod
    async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработчик команды /start"""
        user = update.effective_user
        
        logger.info(f"User {user.id} ({user.username}) started the bot")
        
        # Проверяем, есть ли уже заявка от этого пользователя
        existing_app = db_manager.get_all_applications()
        user_app = next((app for app in existing_app if app.user_id == str(user.id)), None)
        
        if user_app:
            await update.message.reply_text(
                "📋 <b>У вас уже есть активная заявка!</b>\\n\\n"
                "Мы рассмотрим вашу анкету и свяжемся с вами в ближайшее время.\\n\\n"
                "Следите за обновлениями в @battle_couriers",
                parse_mode='HTML'
            )
            return
        
        # Проверяем, существует ли видео
        if os.path.exists(config.WELCOME_VIDEO_PATH):
            try:
                with open(config.WELCOME_VIDEO_PATH, 'rb') as video:
                    await update.message.reply_video(
                        video=video,
                        caption=config.WELCOME_TEXT,
                        parse_mode='HTML',
                        reply_markup=InlineKeyboardMarkup([
                            [InlineKeyboardButton("🚀 ПОГНАЛИ", callback_data="start_application")]
                        ])
                    )
            except Exception as e:
                logger.error(f"Error sending video: {e}")
                await update.message.reply_text(
                    config.WELCOME_TEXT,
                    parse_mode='HTML',
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("🚀 ПОГНАЛИ", callback_data="start_application")]
                    ])
                )
        else:
            logger.warning(f"Welcome video not found at {config.WELCOME_VIDEO_PATH}")
            await update.message.reply_text(
                config.WELCOME_TEXT,
                parse_mode='HTML',
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🚀 ПОГНАЛИ", callback_data="start_application")]
                ])
            )
    
    @staticmethod
    async def start_application_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Обработчик нажатия кнопки ПОГНАЛИ"""
        query = update.callback_query
        await query.answer()
        
        user = update.effective_user
        logger.info(f"User {user.id} started application form")
        
        await query.edit_message_text(
            "📝 <b>АНКЕТА УЧАСТНИКА</b>\\n\\n"
            "Отвечайте на вопросы максимально честно и подробно. "
            "Это поможет нам лучше узнать вас!\\n\\n"
            "Начинаем!",
            parse_mode='HTML'
        )
        
        # Создаем данные пользователя
        user_data = bot_states.get_user_data(user.id)
        user_data.update({
            'user_id': str(user.id),
            'username': user.username
        })
        
        # Переходим к первому вопросу
        await context.bot.send_message(
            chat_id=user.id,
            text=config.FORM_FIELDS['full_name']['question'],
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("❌ Отменить", callback_data="cancel_application")]
            ])
        )
        
        return FULL_NAME
    
    @staticmethod
    async def get_full_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Получение ФИО"""
        user_data = bot_states.get_user_data(update.effective_user.id)
        full_name = update.message.text.strip()
        
        if not full_name or len(full_name) < 5:
            await update.message.reply_text(
                "❌ Введите корректное ФИО (минимум 5 символов)",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("❌ Отменить", callback_data="cancel_application")]
                ])
            )
            return FULL_NAME
        
        user_data['full_name'] = full_name
        
        await update.message.reply_text(
            config.FORM_FIELDS['age']['question'],
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_name")]
            ])
        )
        
        return AGE
    
    @staticmethod
    async def get_age(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Получение возраста"""
        user_data = bot_states.get_user_data(update.effective_user.id)
        age_text = update.message.text.strip()
        
        try:
            age = int(age_text)
            if not (config.VALIDATION_RULES['age']['min'] <= age <= config.VALIDATION_RULES['age']['max']):
                raise ValueError()
        except ValueError:
            await update.message.reply_text(
                f"❌ Введите возраст от {config.VALIDATION_RULES['age']['min']} до {config.VALIDATION_RULES['age']['max']} лет",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_age")]
                ])
            )
            return AGE
        
        user_data['age'] = age
        
        await update.message.reply_text(
            config.FORM_FIELDS['phone']['question'],
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_name")]
            ])
        )
        
        return PHONE
    
    @staticmethod
    async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Получение телефона"""
        user_data = bot_states.get_user_data(update.effective_user.id)
        phone = update.message.text.strip()
        
        if not re.match(config.VALIDATION_RULES['phone_pattern'], phone):
            await update.message.reply_text(
                "❌ Введите корректный номер телефона (например: +7 (999) 123-45-67)",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_age")]
                ])
            )
            return PHONE
        
        user_data['phone'] = phone
        
        await update.message.reply_text(
            config.FORM_FIELDS['email']['question'],
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_age")]
            ])
        )
        
        return EMAIL
    
    @staticmethod
    async def get_email(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Получение email"""
        user_data = bot_states.get_user_data(update.effective_user.id)
        email = update.message.text.strip().lower()
        
        if not re.match(config.VALIDATION_RULES['email_pattern'], email):
            await update.message.reply_text(
                "❌ Введите корректный email адрес",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_phone")]
                ])
            )
            return EMAIL
        
        user_data['email'] = email
        
        await update.message.reply_text(
            config.FORM_FIELDS['social_links']['question'],
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_phone")],
                [InlineKeyboardButton("⏭️ Пропустить", callback_data="skip_social")]
            ])
        )
        
        return SOCIAL_LINKS
    
    @staticmethod
    async def get_social_links(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Получение ссылок на соцсети"""
        user_data = bot_states.get_user_data(update.effective_user.id)
        social_links = update.message.text.strip()
        
        user_data['social_links'] = social_links if social_links else None
        
        await update.message.reply_text(
            config.FORM_FIELDS['motivation']['question'],
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_email")]
            ])
        )
        
        return MOTIVATION
    
    @staticmethod
    async def get_motivation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Получение мотивации"""
        user_data = bot_states.get_user_data(update.effective_user.id)
        motivation = update.message.text.strip()
        
        if len(motivation) < 50:
            await update.message.reply_text(
                "❌ Расскажите подробнее о вашей мотивации (минимум 50 символов)",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_social")]
                ])
            )
            return MOTIVATION
        
        user_data['motivation'] = motivation
        
        # Показываем итоговую анкету
        await show_final_form(update, context, user_data)
        
        # Сохраняем заявку
        try:
            application = db_manager.create_application(user_data)
            logger.info(f"Application created for user {update.effective_user.id}: {application.id}")
            
            # Отправляем сообщение об успехе
            await context.bot.send_message(
                chat_id=update.effective_user.id,
                text=config.SUCCESS_MESSAGE,
                parse_mode='HTML'
            )
            
        except Exception as e:
            logger.error(f"Error creating application: {e}")
            await context.bot.send_message(
                chat_id=update.effective_user.id,
                text="❌ Произошла ошибка при сохранении заявки. Попробуйте позже."
            )
        
        # Очищаем данные пользователя
        bot_states.clear_user_data(update.effective_user.id)
        
        return ConversationHandler.END
    
    @staticmethod
    async def cancel_application(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Отмена заполнения анкеты"""
        query = update.callback_query
        await query.answer()
        
        bot_states.clear_user_data(update.effective_user.id)
        
        await query.edit_message_text(
            "❌ <b>Заполнение анкеты отменено</b>\\n\\n"
            "Если передумаете, используйте команду /start",
            parse_mode='HTML'
        )
        
        return ConversationHandler.END
    
    @staticmethod
    async def skip_social_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Пропуск соцсетей"""
        user_data = bot_states.get_user_data(update.effective_user.id)
        user_data['social_links'] = None
        
        query = update.callback_query
        await query.answer()
        
        await query.edit_message_text(
            config.FORM_FIELDS['motivation']['question']
        )
        
        return MOTIVATION

async def show_final_form(update: Update, context: ContextTypes.DEFAULT_TYPE, user_data: Dict[str, Any]):
    """Показ итоговой анкеты"""
    final_text = "📋 <b>ИТОГОВАЯ АНКЕТА</b>\\n\\n"
    final_text += f"📝 ФИО: {user_data['full_name']}\\n"
    final_text += f"🎂 Возраст: {user_data['age']}\\n"
    final_text += f"📱 Телефон: {user_data['phone']}\\n"
    final_text += f"📧 Email: {user_data['email']}\\n"
    
    if user_data.get('social_links'):
        final_text += f"🌐 Соцсети: {user_data['social_links']}\\n"
    else:
        final_text += "🌐 Соцсети: Не указаны\\n"
    
    final_text += f"💭 Мотивация: {user_data['motivation'][:100]}{'...' if len(user_data['motivation']) > 100 else ''}\\n\\n"
    final_text += "✅ Подтверждаете отправку анкеты?"
    
    keyboard = [
        [InlineKeyboardButton("✅ Отправить анкету", callback_data="submit_application")],
        [InlineKeyboardButton("❌ Отменить", callback_data="cancel_application")]
    ]
    
    # Обновляем сообщение если это callback query
    if update.callback_query:
        await update.callback_query.edit_message_text(
            final_text,
            parse_mode='HTML',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await update.message.reply_text(
            final_text,
            parse_mode='HTML',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

async def submit_application_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Подтверждение отправки анкеты"""
    query = update.callback_query
    await query.answer()
    
    user_data = bot_states.get_user_data(update.effective_user.id)
    
    try:
        application = db_manager.create_application(user_data)
        logger.info(f"Application submitted by user {update.effective_user.id}: {application.id}")
        
        await query.edit_message_text(
            config.SUCCESS_MESSAGE,
            parse_mode='HTML'
        )
        
        # Уведомляем админов о новой заявке
        await notify_admins_new_application(context, application)
        
    except Exception as e:
        logger.error(f"Error submitting application: {e}")
        await query.edit_message_text(
            "❌ Произошла ошибка при отправке анкеты. Попробуйте позже."
        )
    
    bot_states.clear_user_data(update.effective_user.id)
    return ConversationHandler.END

async def notify_admins_new_application(context: ContextTypes.DEFAULT_TYPE, application: ApplicationModel):
    """Уведомление админов о новой заявке"""
    message = f"🆕 <b>НОВАЯ ЗАЯВКА!</b>\\n\\n"
    message += f"👤 ID: {application.id}\\n"
    message += f"📝 ФИО: {application.full_name}\\n"
    message += f"🎂 Возраст: {application.age}\\n"
    message += f"📱 Телефон: {application.phone}\\n"
    message += f"📧 Email: {application.email}\\n"
    message += f"⏰ Дата: {application.created_at.strftime('%d.%m.%Y %H:%M')}\\n\\n"
    message += "🔗 Используйте /admin для просмотра всех заявок"
    
    for admin_id in config.ADMIN_IDS:
        try:
            await context.bot.send_message(
                chat_id=admin_id,
                text=message,
                parse_mode='HTML'
            )
        except Exception as e:
            logger.error(f"Failed to notify admin {admin_id}: {e}")

# Настройка ConversationHandler
application_handler = ConversationHandler(
    entry_points=[
        CallbackQueryHandler(ApplicationForm.start_application_callback, pattern="^start_application$")
    ],
    states={
        FULL_NAME: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, ApplicationForm.get_full_name),
            CallbackQueryHandler(ApplicationForm.cancel_application, pattern="^cancel_application$")
        ],
        AGE: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, ApplicationForm.get_age),
            CallbackQueryHandler(lambda u, c: FULL_NAME, pattern="^back_to_name$")
        ],
        PHONE: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, ApplicationForm.get_phone),
            CallbackQueryHandler(lambda u, c: AGE, pattern="^back_to_age$")
        ],
        EMAIL: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, ApplicationForm.get_email),
            CallbackQueryHandler(lambda u, c: PHONE, pattern="^back_to_phone$")
        ],
        SOCIAL_LINKS: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, ApplicationForm.get_social_links),
            CallbackQueryHandler(ApplicationForm.skip_social_callback, pattern="^skip_social$"),
            CallbackQueryHandler(lambda u, c: EMAIL, pattern="^back_to_email$")
        ],
        MOTIVATION: [
            MessageHandler(filters.TEXT & ~filters.COMMAND, ApplicationForm.get_motivation),
            CallbackQueryHandler(lambda u, c: SOCIAL_LINKS, pattern="^back_to_social$")
        ]
    },
    fallbacks=[
        CommandHandler("cancel", ApplicationForm.cancel_application),
        CallbackQueryHandler(ApplicationForm.cancel_application, pattern="^cancel_application$")
    ]
)