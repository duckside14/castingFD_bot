"""
Админ-панель для управления заявками
"""

import asyncio
import logging
from typing import Dict, Any, List
from datetime import datetime
import json
from io import BytesIO

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler, MessageHandler, filters

from config import config
from database import DatabaseManager, Application as ApplicationModel

logger = logging.getLogger(__name__)

class AdminPanel:
    """Класс админ-панели"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.admin_data: Dict[int, Dict[str, Any]] = {}
    
    def get_admin_data(self, admin_id: int) -> Dict[str, Any]:
        if admin_id not in self.admin_data:
            self.admin_data[admin_id] = {'page': 1, 'filter': 'all'}
        return self.admin_data[admin_id]
    
    async def admin_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Главное меню админ-панели"""
        if not self._is_admin(update.effective_user.id):
            await update.message.reply_text("❌ У вас нет доступа к админ-панели")
            return
        
        stats = self.db_manager.get_statistics()
        
        keyboard = [
            [InlineKeyboardButton(f"📋 Все заявки ({stats['total']})", callback_data="admin_all")],
            [InlineKeyboardButton(f"⏳ Ожидают ({stats['pending']})", callback_data="admin_pending")],
            [InlineKeyboardButton(f"✅ Обработаны ({stats['processed']})", callback_data="admin_processed")],
            [InlineKeyboardButton("📊 Статистика", callback_data="admin_stats")],
            [InlineKeyboardButton("📥 Экспорт в Excel", callback_data="admin_export")]
        ]
        
        await update.message.reply_text(
            f"<b>🎛️ АДМИН-ПАНЕЛЬ</b>\\n\\n"
            f"📊 Общая статистика:\\n"
            f"• Всего заявок: {stats['total']}\\n"
            f"• Ожидают обработки: {stats['pending']}\\n"
            f"• Обработано: {stats['processed']}\\n"
            f"• Прогресс: {stats['processed_percent']}%",
            parse_mode='HTML',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def admin_applications_list(self, update: Update, context: ContextTypes.DEFAULT_TYPE, filter_type: str = 'all') -> None:
        """Список заявок"""
        query = update.callback_query
        await query.answer()
        
        admin_data = self.get_admin_data(update.effective_user.id)
        admin_data['filter'] = filter_type
        admin_data['page'] = 1
        
        # Получаем заявки
        if filter_type == 'pending':
            applications = self.db_manager.get_all_applications(processed=False)
            title = "⏳ ОЖИДАЮЩИЕ ЗАЯВКИ"
        elif filter_type == 'processed':
            applications = self.db_manager.get_all_applications(processed=True)
            title = "✅ ОБРАБОТАННЫЕ ЗАЯВКИ"
        else:
            applications = self.db_manager.get_all_applications()
            title = "📋 ВСЕ ЗАЯВКИ"
        
        if not applications:
            await query.edit_message_text(
                f"{title}\\n\\n📭 Заявок не найдено",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ Назад", callback_data="admin_back")]
                ])
            )
            return
        
        # Пагинация
        page_size = 5
        total_pages = (len(applications) + page_size - 1) // page_size
        admin_data['total_pages'] = total_pages
        
        current_page = admin_data['page']
        start_idx = (current_page - 1) * page_size
        end_idx = start_idx + page_size
        page_applications = applications[start_idx:end_idx]
        
        # Формируем сообщение
        message = f"<b>{title}</b>\\n\\n"
        
        for i, app in enumerate(page_applications, start_idx + 1):
            status_icon = "✅" if app.is_processed else "⏳"
            message += f"{i}. {status_icon} <b>{app.full_name}</b> ({app.age} лет)\\n"
            message += f"   📱 {app.phone} | 📧 {app.email}\\n"
            message += f"   📅 {app.created_at.strftime('%d.%m.%Y %H:%M')}\\n\\n"
        
        message += f"📄 Страница {current_page} из {total_pages}"
        
        # Кнопки навигации
        keyboard = []
        
        # Кнопки для каждой заявки
        for app in page_applications:
            keyboard.append([
                InlineKeyboardButton(
                    f"👤 {app.full_name[:20]}{'...' if len(app.full_name) > 20 else ''}",
                    callback_data=f"admin_view_{app.id}"
                )
            ])
        
        # Навигация по страницам
        nav_buttons = []
        if current_page > 1:
            nav_buttons.append(InlineKeyboardButton("⬅️ Назад", callback_data="admin_prev_page"))
        if current_page < total_pages:
            nav_buttons.append(InlineKeyboardButton("Вперёд ➡️", callback_data="admin_next_page"))
        
        if nav_buttons:
            keyboard.append(nav_buttons)
        
        keyboard.append([InlineKeyboardButton("⬅️ Главное меню", callback_data="admin_back")])
        
        await query.edit_message_text(
            message,
            parse_mode='HTML',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def admin_view_application(self, update: Update, context: ContextTypes.DEFAULT_TYPE, app_id: int) -> None:
        """Просмотр заявки"""
        query = update.callback_query
        await query.answer()
        
        application = self.db_manager.get_application_by_id(app_id)
        if not application:
            await query.edit_message_text("❌ Заявка не найдена")
            return
        
        # Формируем детальный просмотр
        message = f"<b>📋 ЗАЯВКА #{application.id}</b>\\n\\n"
        message += f"👤 <b>ФИО:</b> {application.full_name}\\n"
        message += f"🎂 <b>Возраст:</b> {application.age}\\n"
        message += f"📱 <b>Телефон:</b> {application.phone}\\n"
        message += f"📧 <b>Email:</b> {application.email}\\n"
        
        if application.username:
            message += f"👤 <b>Username:</b> @{application.username}\\n"
        
        if application.social_links:
            message += f"🌐 <b>Соцсети:</b> {application.social_links}\\n"
        
        message += f"📅 <b>Дата подачи:</b> {application.created_at.strftime('%d.%m.%Y %H:%M:%S')}\\n"
        message += f"📝 <b>Статус:</b> {'✅ Обработана' if application.is_processed else '⏳ Ожидает'}\\n\\n"
        
        message += f"<b>💭 Мотивация:</b>\\n{application.motivation}"
        
        # Кнопки управления
        keyboard = []
        
        if not application.is_processed:
            keyboard.append([
                InlineKeyboardButton("✅ Отметить как обработанную", callback_data=f"admin_mark_processed_{app_id}")
            ])
        else:
            keyboard.append([
                InlineKeyboardButton("⏳ Отметить как необработанную", callback_data=f"admin_mark_unprocessed_{app_id}")
            ])
        
        keyboard.append([
            InlineKeyboardButton("📱 Связаться", callback_data=f"admin_contact_{app_id}")
        ])
        
        keyboard.append([
            InlineKeyboardButton("⬅️ К списку", callback_data=f"admin_back_to_list_{self.get_admin_data(update.effective_user.id)['filter']}")
        ])
        
        await query.edit_message_text(
            message,
            parse_mode='HTML',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def admin_mark_processed(self, update: Update, context: ContextTypes.DEFAULT_TYPE, app_id: int) -> None:
        """Отметка заявки как обработанной"""
        query = update.callback_query
        await query.answer()
        
        if self.db_manager.mark_as_processed(app_id):
            logger.info(f"Application {app_id} marked as processed by admin {update.effective_user.id}")
            
            # Обновляем просмотр заявки
            await self.admin_view_application(update, context, app_id)
        else:
            await query.answer("❌ Ошибка при обновлении статуса")
    
    async def admin_mark_unprocessed(self, update: Update, context: ContextTypes.DEFAULT_TYPE, app_id: int) -> None:
        """Отметка заявки как необработанной"""
        query = update.callback_query
        await query.answer()
        
        # Временно используем марк как обработанный с обратным действием
        if self.db_manager.mark_as_processed(app_id):
            # Двойная отметка вернет в исходное состояние
            logger.info(f"Application {app_id} unmarked as processed by admin {update.effective_user.id}")
            await self.admin_view_application(update, context, app_id)
        else:
            await query.answer("❌ Ошибка при обновлении статуса")
    
    async def admin_pagination(self, update: Update, context: ContextTypes.DEFAULT_TYPE, direction: str) -> None:
        """Пагинация списка заявок"""
        query = update.callback_query
        await query.answer()
        
        admin_data = self.get_admin_data(update.effective_user.id)
        
        if direction == "prev" and admin_data['page'] > 1:
            admin_data['page'] -= 1
        elif direction == "next" and admin_data['page'] < admin_data['total_pages']:
            admin_data['page'] += 1
        
        await self.admin_applications_list(update, context, admin_data['filter'])
    
    async def admin_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Детальная статистика"""
        query = update.callback_query
        await query.answer()
        
        stats = self.db_manager.get_statistics()
        all_apps = self.db_manager.get_all_applications()
        
        # Анализ по возрастам
        ages = [app.age for app in all_apps if app.age]
        avg_age = sum(ages) / len(ages) if ages else 0
        
        # Анализ по дням подачи
        today = datetime.now().date()
        today_apps = [app for app in all_apps if app.created_at.date() == today]
        
        message = f"<b>📊 ДЕТАЛЬНАЯ СТАТИСТИКА</b>\\n\\n"
        message += f"📈 <b>Основные показатели:</b>\\n"
        message += f"• Всего заявок: {stats['total']}\\n"
        message += f"• Обработано: {stats['processed']} ({stats['processed_percent']}%)\\n"
        message += f"• Ожидают: {stats['pending']}\\n"
        message += f"• Сегодня подано: {len(today_apps)}\\n\\n"
        
        message += f"👥 <b>Анализ участников:</b>\\n"
        message += f"• Средний возраст: {avg_age:.1f} лет\\n"
        message += f"• Минимальный возраст: {min(ages) if ages else 'Нет данных'}\\n"
        message += f"• Максимальный возраст: {max(ages) if ages else 'Нет данных'}\\n\\n"
        
        message += f"📅 <b>Активность по дням:</b>\\n"
        for i in range(7):
            date = today.replace(day=today.day - i)
            day_apps = [app for app in all_apps if app.created_at.date() == date]
            date_str = date.strftime('%d.%m')
            weekday = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс'][date.weekday()]
            message += f"• {date_str} ({weekday}): {len(day_apps)} заявок\\n"
        
        await query.edit_message_text(
            message,
            parse_mode='HTML',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ Назад", callback_data="admin_back")]
            ])
        )
    
    async def admin_export(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Экспорт в Excel"""
        query = update.callback_query
        await query.answer()
        
        applications = self.db_manager.get_all_applications()
        if not applications:
            await query.edit_message_text(
                "❌ Нет заявок для экспорта",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ Назад", callback_data="admin_back")]
                ])
            )
            return
        
        # Создаем Excel файл
        import pandas as pd
        
        data = [app.to_excel_row() for app in applications]
        df = pd.DataFrame(data)
        
        # Создаем файл в памяти
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Заявки', index=False)
            
            # Форматирование
            worksheet = writer.sheets['Заявки']
            for column in worksheet.columns:
                max_length = 0
                column = [cell for cell in column]
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column[0].column_letter].width = adjusted_width
        
        buffer.seek(0)
        
        # Отправляем файл
        filename = f"applications_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        await context.bot.send_document(
            chat_id=update.effective_user.id,
            document=buffer,
            filename=filename,
            caption=f"📥 Экспорт заявок ({len(applications)} записей)"
        )
        
        await query.edit_message_text(
            f"✅ Файл экспортирован: {filename}\\n\\n"
            f"Всего записей: {len(applications)}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ Назад", callback_data="admin_back")]
            ])
        )
    
    def _is_admin(self, user_id: int) -> bool:
        """Проверка прав администратора"""
        return user_id in config.ADMIN_IDS

# Создаем экземпляр админ-панели
admin_panel = AdminPanel(db_manager)

# Обработчики админ-команд
async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Команда /admin"""
    await admin_panel.admin_start(update, context)

async def admin_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик callback-запросов админ-панели"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    # Навигация
    if data == "admin_back":
        await admin_panel.admin_start(update, context)
    elif data == "admin_all":
        await admin_panel.admin_applications_list(update, context, 'all')
    elif data == "admin_pending":
        await admin_panel.admin_applications_list(update, context, 'pending')
    elif data == "admin_processed":
        await admin_panel.admin_applications_list(update, context, 'processed')
    elif data == "admin_stats":
        await admin_panel.admin_stats(update, context)
    elif data == "admin_export":
        await admin_panel.admin_export(update, context)
    elif data == "admin_prev_page":
        await admin_panel.admin_pagination(update, context, "prev")
    elif data == "admin_next_page":
        await admin_panel.admin_pagination(update, context, "next")
    
    # Просмотр заявок
    elif data.startswith("admin_view_"):
        app_id = int(data.split("_")[-1])
        await admin_panel.admin_view_application(update, context, app_id)
    
    elif data.startswith("admin_mark_processed_"):
        app_id = int(data.split("_")[-1])
        await admin_panel.admin_mark_processed(update, context, app_id)
    
    elif data.startswith("admin_mark_unprocessed_"):
        app_id = int(data.split("_")[-1])
        await admin_panel.admin_mark_unprocessed(update, context, app_id)
    
    # Возврат к списку
    elif data.startswith("admin_back_to_list_"):
        filter_type = data.split("_")[-1]
        await admin_panel.admin_applications_list(update, context, filter_type)