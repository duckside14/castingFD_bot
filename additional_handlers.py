"""
Дополнительные обработчики для навигации в боте
"""

from telegram.ext import ContextTypes, CallbackQueryHandler
from admin_panel import admin_panel

async def back_to_name_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Возврат к вводу ФИО"""
    from main_bot import FULL_NAME
    from config import config
    
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        config.FORM_FIELDS['full_name']['question'],
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("❌ Отменить", callback_data="cancel_application")]
        ])
    )
    
    return FULL_NAME

async def back_to_age_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Возврат к вводу возраста"""
    from main_bot import AGE
    from config import config
    
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        config.FORM_FIELDS['age']['question'],
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_name")]
        ])
    )
    
    return AGE

async def back_to_phone_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Возврат к вводу телефона"""
    from main_bot import PHONE
    from config import config
    
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        config.FORM_FIELDS['phone']['question'],
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_age")]
        ])
    )
    
    return PHONE

async def back_to_email_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Возврат к вводу email"""
    from main_bot import EMAIL
    from config import config
    
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        config.FORM_FIELDS['email']['question'],
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_phone")]
        ])
    )
    
    return EMAIL

async def back_to_social_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Возврат к вводу соцсетей"""
    from main_bot import SOCIAL_LINKS
    from config import config
    from main_bot import ApplicationForm
    
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text(
        config.FORM_FIELDS['social_links']['question'],
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_email")],
            [InlineKeyboardButton("⏭️ Пропустить", callback_data="skip_social")]
        ])
    )
    
    return SOCIAL_LINKS

async def contact_callback(update: Update, context: ContextTypes.DEFAULT_TYPE, app_id: int) -> None:
    """Обработка контактов"""
    query = update.callback_query
    await query.answer()
    
    application = db_manager.get_application_by_id(app_id)
    if not application:
        await query.edit_message_text("❌ Заявка не найдена")
        return
    
    contact_info = f"""
👤 <b>Контактная информация для связи</b>

📱 Телефон: {application.phone}
📧 Email: {application.email}
"""
    
    if application.username:
        contact_info += f"👤 Telegram: @{application.username}\\n"
    
    await query.edit_message_text(
        contact_info,
        parse_mode='HTML',
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("📱 Позвонить", url=f"tel:{application.phone.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')}")],
            [InlineKeyboardButton("📧 Написать email", url=f"mailto:{application.email}")],
            [InlineKeyboardButton("⬅️ К заявке", callback_data=f"admin_view_{app_id}")]
        ])
    )

from main_bot import db_manager