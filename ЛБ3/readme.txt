

## Функціонал

* **API Endpoints:**
    * `GET /items` - Отримати список товарів.
    * `POST /items` - Створити товар.
    * `GET /items/<id>` - Отримати товар за ID.
    * `PUT /items/<id>` - Оновити товар.
    * `DELETE /items/<id>` - Видалити товар.
* **Authentication:** HTTP Basic Auth (Login: `admin`, Pass: `secret`).
* **Data Storage:** SQLite (`shop.db` створюється автоматично).
* **Format:** JSON.

## Встановлення та запуск

1. Встановіть залежності:
   ```bash
   pip install -r req.txt
