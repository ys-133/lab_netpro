import asyncio
from telethon import TelegramClient, events, types
import sys

# Пытаемся импортировать конфиг с ключами
# Если файла нет, скрипт выдаст ошибку с инструкцией
try:
    import tg_config
except ImportError:
    print("[!] ОШИБКА: Файл конфигурации 'tg_config.py' не найден.")
    print("1. Скопируйте 'tg_config.py.example' в 'tg_config.py'")
    print("2. Заполните API_ID и API_HASH в новом файле.")
    sys.exit(1)

# --- КОНФИГУРАЦИЯ ЗАДАЧИ ---
# Чат или канал для парсинга пользователей.
# Можно использовать @username или ссылку приглашение
TARGET_CHAT = '@telegram' # Например, официальный канал новостей Telegram

# Кому отправлять тестовое сообщение.
# 'me' - это отправка самому себе в "Избранное" (Saved Messages). Самый безопасный тест.
MESSAGE_RECIPIENT = 'me'
MESSAGE_TEXT = "Привет! Это тестовое сообщение от скрипта на Python (Telethon)."

# Инициализация клиента
client = TelegramClient(tg_config.SESSION_NAME, tg_config.API_ID, tg_config.API_HASH)

async def dump_chat_participants(target_chat_entity):
    """
    Функция для получения и вывода списка участников чата/канала.
    """
    print(f"\n[*] Начинаю парсинг пользователей из: {target_chat_entity}...")
    try:
        # Получаем объект чата
        entity = await client.get_entity(target_chat_entity)
        
        count = 0
        print(f"--- Участники {entity.title} ---")
        
        # iter_participants итерируется по пользователям.
        # Можно добавить limit=N, чтобы не парсить огромные чаты целиком.
        async for user in client.iter_participants(entity, limit=20):
            if not user.deleted:
                # Формируем читаемое имя
                full_name = (user.first_name or "") + " " + (user.last_name or "")
                username = f"(@{user.username})" if user.username else "No username"
                print(f"ID: {user.id} | Name: {full_name.strip()} {username}")
                count += 1
                
        print(f"--- Всего получено (с учетом лимита): {count} пользователей ---")

    except ValueError:
        print(f"[!] Ошибка: Чат/Канал '{target_chat_entity}' не найден или является приватным.")
    except Exception as e:
        print(f"[!] Ошибка при парсинге: {e}")

async def send_test_message(recipient, message):
    """
    Функция для отправки сообщения контакту или в чат.
    """
    print(f"\n[*] Попытка отправки сообщения получателю: {recipient}...")
    try:
        await client.send_message(recipient, message)
        print(f"[+] Сообщение успешно отправлено!")
    except Exception as e:
        print(f"[!] Не удалось отправить сообщение: {e}")

async def main():
    """
    Главная асинхронная функция.
    """
    # 1. Выполнение задания: Получить список пользователей
    # Для примера используем публичный чат.
    # ВАЖНО: Парсинг работает только если вы состоите в чате,
    # или если это публичный канал/супергруппа.
    await dump_chat_participants(TARGET_CHAT)
    
    # 2. Выполнение задания: Отправить сообщение
    await send_test_message(MESSAGE_RECIPIENT, MESSAGE_TEXT)


async def run():
    print("[*] Подключение к Telegram...")
    await client.start()
    print("[+] Успешно подключено!\n")
    await main()

if __name__ == "__main__":
    asyncio.run(run())
