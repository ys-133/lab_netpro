import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta

# --- КОНФИГУРАЦИЯ ---
# Базовый URL API НБУ
BASE_URL = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange"
# Валюты, которые мы хотим отслеживать (коды ISO 4217)
TARGET_CURRENCIES = ['USD', 'EUR']
# Количество дней для анализа (предыдущая неделя)
DAYS_TO_ANALYZE = 7

def get_nbu_data_for_last_week():
    """
    Получает курсы валют с сайта НБУ за последние DAYS_TO_ANALYZE дней.
    Возвращает список словарей с очищенными данными.
    """
    data_list = []
    today = datetime.now()

    # Цикл по последним 7 дням (начиная со вчерашнего)
    print(f"[*] Начинаю сбор данных с сайта НБУ за последние {DAYS_TO_ANALYZE} дней...")
    for i in range(1, DAYS_TO_ANALYZE + 1):
        # Вычисляем дату
        target_date = today - timedelta(days=i)
        # Форматируем дату для API (YYYYMMDD)
        date_str_api = target_date.strftime("%Y%m%d")
        # Форматируем дату для удобного чтения человеком
        date_str_readable = target_date.strftime("%Y-%m-%d")

        # Формируем параметры запроса
        params = {
            'date': date_str_api,
            'json': ''
        }

        try:
            response = requests.get(BASE_URL, params=params, timeout=10)
            response.raise_for_status() # Вызовет исключение, если ответ не 200 OK
            json_data = response.json()

            # Создаем словарь для текущей даты
            daily_rates = {'date': date_str_readable}

            # Фильтруем только нужные валюты
            found_currencies = 0
            for item in json_data:
                if item['cc'] in TARGET_CURRENCIES:
                    daily_rates[item['cc']] = item['rate']
                    found_currencies += 1
            
            if found_currencies > 0:
                data_list.append(daily_rates)
                print(f"[+] Данные за {date_str_readable} получены.")
            else:
                print(f"[-] Данные за {date_str_readable} не содержат нужных валют.")

        except requests.exceptions.RequestException as e:
            print(f"[!] Ошибка при запросе даты {date_str_readable}: {e}")

    # Сортируем данные по дате по возрастанию (для корректного графика)
    data_list.sort(key=lambda x: x['date'])
    return data_list

def plot_currency_rates(data_list):
    """
    Строит график изменения курсов валют на основе полученных данных
    используя matplotlib.
    """
    if not data_list:
        print("[!] Нет данных для построения графика.")
        return

    # Преобразуем список словарей в DataFrame (таблицу) Pandas для удобства
    df = pd.DataFrame(data_list)
    
    # Настройка графика
    plt.figure(figsize=(10, 6)) # Размер фигуры в дюймах
    
    # Строим линии для каждой валюты
    for curr in TARGET_CURRENCIES:
        if curr in df.columns:
            plt.plot(df['date'], df[curr], marker='o', linestyle='-', label=f'{curr} Курс')

    # Добавление заголовка и подписей осей
    plt.title(f'Курс валют НБУ за последние {DAYS_TO_ANALYZE} дней', fontsize=14)
    plt.xlabel('Дата', fontsize=12)
    plt.ylabel('Курс (Гривна)', fontsize=12)

    # Включение сетки для удобства чтения
    plt.grid(True, which='both', linestyle='--', linewidth=0.5)
    
    # Добавление легенды
    plt.legend()
    
    # Поворот подписей дат, чтобы они не накладывались
    plt.xticks(rotation=45)
    
    # Автоматическая корректировка макета, чтобы все влезало
    plt.tight_layout()

    # Сохранение графика в файл (опционально)
    # plt.savefig('nbu_rates.png')
    print("[*] График построен. Открываю окно с графиком...")
    
    # Отображение графика
    plt.show()

if __name__ == "__main__":
    # 1. Получаем данные
    rates_data = get_nbu_data_for_last_week()
    
    # 2. Если данные есть, строим график
    if rates_data:
        # Вывод полученных данных в консоль для проверки
        print("\nПолученные данные:")
        for day in rates_data:
            print(day)
        print("-" * 30)
        plot_currency_rates(rates_data)
