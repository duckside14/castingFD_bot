"""
Генератор тестовых данных для демонстрации бота
"""

import random
from datetime import datetime, timedelta
from database import DatabaseManager

# Примеры данных для тестирования
FIRST_NAMES = [
    "Александр", "Дмитрий", "Максим", "Иван", "Андрей", "Сергей", "Анна", "Екатерина", 
    "Мария", "Ольга", "Наталья", "Елена", "Павел", "Владимир", "Николай", "Татьяна",
    "Евгений", "Олег", "Алексей", "Роман", "Виктория", "Анастасия", "Ксения", "Полина"
]

LAST_NAMES = [
    "Иванов", "Петров", "Сидоров", "Козлов", "Смирнов", "Кузнецов", "Попов", "Лебедев",
    "Егоров", "Новиков", "Морозов", "Волков", "Соколов", "Зайцев", "Федоров", "Васильев",
    "Соловьева", "Романова", "Григорьева", "Орлова", "Николаева", "Кузнецова", "Павлова"
]

MOTIVATIONS = [
    "Я всегда мечтал стать курьером и показать всем, что можно зарабатывать честным трудом!",
    "Готова к новым вызовам и хочу доказать, что девушки тоже могут быть лучшими курьерами!",
    "Мне нравится общаться с людьми и помогать им. Курьерская работа - это отличная возможность!",
    "Ищу способ заработать и приобрести новый опыт. Считаю, что это отличная возможность!",
    "Хочу попробовать себя в новой сфере и показать свои способности в соревновании!",
    "У меня есть велосипед и отличная физическая форма. Готов к любым испытаниям!",
    "Мне нравится быстрый темп работы и возможность помогать людям каждый день!",
    "Хочу показать характер и доказать, что настоящие бойцы не сдаются!",
    "Готова к новым знакомствам и интересным историям, которые ждут каждого курьера!",
    "Ищу способ самореализации и заработка в динамичной среде!"
]

PHONE_PREFIXES = ["+7 (9", "+7 (8", "+7 (9", "+7 (8"]
CITIES = [
    "Москва", "Санкт-Петербург", "Новосибирск", "Екатеринбург", "Казань", 
    "Нижний Новгород", "Челябинск", "Самара", "Омск", "Ростов-на-Дону"
]

SOCIAL_PREFIXES = [
    "https://instagram.com/", "https://vk.com/", "https://t.me/", "https://twitter.com/"
]

def generate_phone():
    """Генерация случайного номера телефона"""
    city_codes = ["495", "812", "383", "343", "843", "831", "351", "846", "381", "863"]
    city_code = random.choice(city_codes)
    number = ''.join([str(random.randint(0, 9)) for _ in range(7)])
    return f"+7 ({city_code}) {number[:3]}-{number[3:5]}-{number[5:7]}"

def generate_email(first_name, last_name):
    """Генерация email"""
    domains = ["gmail.com", "yandex.ru", "mail.ru", "rambler.ru"]
    separators = [".", "_", ""]
    
    first = first_name.lower()
    last = last_name.lower()
    sep = random.choice(separators)
    
    return f"{first}{sep}{last}@{random.choice(domains)}"

def generate_social_link():
    """Генерация ссылки на соцсеть"""
    if random.random() < 0.6:  # 60% пользователей имеют соцсети
        prefix = random.choice(SOCIAL_PREFIXES)
        username = f"{random.choice(['user', 'cool', 'fast', 'runner', 'bike'])}_{random.randint(100, 999)}"
        return prefix + username
    return None

def generate_user_id():
    """Генерация User ID"""
    return str(random.randint(100000000, 999999999))

def generate_username():
    """Генерация username"""
    if random.random() < 0.7:  # 70% имеют username
        return f"user_{random.randint(1000, 9999)}"
    return None

def create_test_applications(db_manager: DatabaseManager, count: int = 50):
    """Создание тестовых заявок"""
    print(f"🧪 Создание {count} тестовых заявок...")
    
    applications_data = []
    
    for i in range(count):
        # Генерируем случайные данные
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        full_name = f"{first_name} {last_name}"
        
        age = random.randint(18, 35)
        phone = generate_phone()
        email = generate_email(first_name, last_name)
        social_links = generate_social_link()
        motivation = random.choice(MOTIVATIONS)
        user_id = generate_user_id()
        username = generate_username()
        
        # Случайное время подачи (последние 30 дней)
        days_ago = random.randint(0, 30)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        application_data = {
            'user_id': user_id,
            'username': username,
            'full_name': full_name,
            'age': age,
            'phone': phone,
            'email': email,
            'social_links': social_links,
            'motivation': motivation,
            'is_processed': random.choice([True, False])
        }
        
        try:
            application = db_manager.create_application(application_data)
            applications_data.append(application.to_dict())
            print(f"✅ Создана заявка #{application.id}: {full_name}")
        except Exception as e:
            print(f"❌ Ошибка при создании заявки: {e}")
    
    print(f"🎉 Готово! Создано {len(applications_data)} тестовых заявок")
    return applications_data

def print_statistics(db_manager: DatabaseManager):
    """Вывод статистики"""
    stats = db_manager.get_statistics()
    all_apps = db_manager.get_all_applications()
    
    print("\n📊 СТАТИСТИКА ТЕСТОВЫХ ДАННЫХ:")
    print(f"Всего заявок: {stats['total']}")
    print(f"Обработано: {stats['processed']}")
    print(f"Ожидают: {stats['pending']}")
    print(f"Прогресс: {stats['processed_percent']}%")
    
    # Анализ по возрастам
    ages = [app.age for app in all_apps if app.age]
    if ages:
        print(f"Средний возраст: {sum(ages) / len(ages):.1f} лет")
        print(f"Возрастной диапазон: {min(ages)}-{max(ages)} лет")
    
    # Статистика по соцсетям
    with_social = len([app for app in all_apps if app.social_links])
    print(f"С соцсетями: {with_social}/{len(all_apps)} ({with_social/len(all_apps)*100:.1f}%)")

if __name__ == "__main__":
    # Создаем тестовые данные
    db_manager = DatabaseManager('sqlite:///test_applications.db')
    
    print("🚀 ГЕНЕРАЦИЯ ТЕСТОВЫХ ДАННЫХ ДЛЯ БОТА")
    print("=" * 50)
    
    # Очищаем существующие тестовые данные
    print("🧹 Очистка старых тестовых данных...")
    
    # Создаем новые тестовые данные
    applications = create_test_applications(db_manager, 50)
    
    # Показываем статистику
    print_statistics(db_manager)
    
    print("\n💾 База данных сохранена в файл: test_applications.db")
    print("🔧 Используйте эту базу для тестирования админ-панели!")
    
    print("\n🎯 Для тестирования:")
    print("1. Скопируйте test_applications.db в bot_applications.db")
    print("2. Или измените DATABASE_URL в config.py")
    print("3. Запустите бота и используйте команду /admin")