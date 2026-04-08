from flask import Flask, request, jsonify, Response
import requests
from datetime import datetime, timedelta

app = Flask(__name__)

# --- [Easy] Проста обробка запиту GET. Повертати "Hello World!" ---
@app.route("/")
def hello_world():
    return "Hello World!"


# --- [Easy-Medium] GET із параметрами, повертає статичне значення ---
# Приклад запиту: http://127.0.0.1:8000/static-currency?today&key=value
@app.route("/static-currency")
def static_currency():
    # Демонстрація отримання параметрів (хоча повертаємо статику)
    args = request.args
    print(f"Отримані параметри: {args}")
    return "USD - 41,5"


# --- [Medium] та [Medium-Hard] Динамічний курс НBU + Обробка заголовків ---
# Приклад запиту: http://127.0.0.1:8000/currency?today або ?yesterday
@app.route("/currency")
def get_currency():
    # 1. Визначаємо дату ([Medium-Hard])
    target_date_str = ""
    
    if 'today' in request.args:
        target_date_str = datetime.now().strftime("%Y%m%d")
    elif 'yesterday' in request.args:
        yesterday = datetime.now() - timedelta(days=1)
        target_date_str = yesterday.strftime("%Y%m%d")
    else:
        return "Error: Please specify param '?today' or '?yesterday'", 400

    # 2. Запит до НБУ ([Medium-Hard])
    # API: https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange
    try:
        nbu_url = f"https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?valcode=USD&date={target_date_str}&json"
        response = requests.get(nbu_url)
        data = response.json()
        
        if not data:
            return "Currency data not found for this date", 404
            
        rate = data[0]['rate']
        exchangedate = data[0]['exchangedate']
        
    except Exception as e:
        return f"External API Error: {str(e)}", 500

    # 3. Обробка заголовків ([Medium])
    # Перевіряємо заголовок Content-Type
    content_type = request.headers.get('Content-Type')

    result_text = f"USD - {rate} ({exchangedate})"

    if content_type == 'application/json':
        return jsonify({
            "currency": "USD",
            "rate": rate,
            "date": exchangedate
        })
    elif content_type == 'application/xml':
        xml_response = f"""<?xml version="1.0" encoding="UTF-8"?>
        <exchange>
            <currency>USD</currency>
            <rate>{rate}</rate>
            <date>{exchangedate}</date>
        </exchange>"""
        return Response(xml_response, mimetype='application/xml')
    else:
        # Повертати звичайний текст, якщо заголовок відсутній або інший
        return result_text

if __name__ == '__main__':
    # [Easy] Запуск веб сервера на порту 8000
    app.run(port=8000, debug=True)
