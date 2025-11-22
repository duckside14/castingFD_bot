"""
Запуск Telegram-бота "Битва Курьеров"
"""

import asyncio
import logging
import os
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler

from config import config
from main_bot import application_handler, ApplicationForm
from admin_panel import admin_command, admin_callback_handler

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Глобальный обработчик ошибок"""
    logger.error(f"Update {update} вызвал ошибку {context.error}")
    
    # Отправляем уведомление администраторам при критических ошибках
    try:
        if update and hasattr(update, 'effective_user'):
            for admin_id in config.ADMIN_IDS:
                await context.bot.send_message(
                    chat_id=admin_id,
                    text=f"⚠️ <b>КРИТИЧЕСКАЯ ОШИБКА!</b>\\n\\n"
                         f"Пользователь: {update.effective_user.username} (ID: {update.effective_user.id})\\n"
                         f"Ошибка: {str(context.error)}\\n\\n"
                         f"Время: {logging.Formatter().formatTime(logging.LogRecord('', 0, '', 0, '', (), None))}",
                    parse_mode='HTML'
                )
    except Exception as e:
        logger.error(f"Не удалось отправить уведомление об ошибке: {e}")

async def startup_notifications():
    """Уведомление о запуске бота"""
    logger.info("🚀 Бот 'Битва Курьеров' запущен!")
    logger.info(f"Token: {config.BOT_TOKEN[:10]}...")
    logger.info(f"Admin IDs: {config.ADMIN_IDS}")

def main():
    """Главная функция запуска бота"""
    
    # Проверка токена
    if config.BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
        logger.error("❌ ОШИБКА: Не указан BOT_TOKEN в config.py или переменных окружения!")
        return
    
    # Проверка админ ID
    if not config.ADMIN_IDS or config.ADMIN_IDS == [0]:
        logger.warning("⚠️ Предупреждение: Не указаны ADMIN_IDS в config.py!")
    
    # Создание приложения
    application = (
        ApplicationBuilder()
        .token(config.BOT_TOKEN)
        .build()
    )
    
    # Добавление обработчиков
    application.add_handler(CommandHandler("start", ApplicationForm.start))
    application.add_handler(CommandHandler("admin", admin_command))
    application.add_handler(CommandHandler("cancel", ApplicationForm.cancel_application))
    
    # Добавление ConversationHandler для формы заявки
    application.add_handler(application_handler)
    
    # Обработчик callback-запросов для админ-панели
    application.add_handler(CallbackQueryHandler(admin_callback_handler))
    
    # Обработчик ошибок
    application.add_error_handler(error_handler)
    
    logger.info("✅ Все обработчики добавлены")
    
    # Запуск бота
    try:
        logger.info("🤖 Запуск бота...")
        application.run_polling(
            allowed_updates=["message", "callback_query"],
            drop_pending_updates=True
        )
    except KeyboardInterrupt:
        logger.info("🛑 Остановка бота...")
    except Exception as e:
        logger.error(f"❌ Критическая ошибка при запуске: {e}")
    finally:
        logger.info("👋 Бот остановлен")

if __name__ == "__main__":
    # Проверка наличия необходимых папок
    os.makedirs("media", exist_ok=True)
    os.makedirs("exports", exist_ok=True)
    
    # Запуск бота
    main()