import requests
import json

BASE_URL = "http://127.0.0.1:5000"
AUTH = ('admin', 'secret')  # Username, Password

def print_response(response, action):
    print(f"--- {action} ---")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Body: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Body: {response.text}")
    print("-" * 30)

def run_tests():
    # 1. Створення товару (POST)
    new_item = {"name": "T-Shirt", "price": 19.99, "size": "M"}
    response = requests.post(f"{BASE_URL}/items", json=new_item, auth=AUTH)
    print_response(response, "POST Create Item")
    
    if response.status_code == 201:
        item_id = response.json().get('id')
    else:
        print("Failed to create item. Exiting.")
        return

    # 2. Отримання всіх товарів (GET List)
    response = requests.get(f"{BASE_URL}/items", auth=AUTH)
    print_response(response, "GET All Items")

    # 3. Отримання конкретного товару (GET Single)
    response = requests.get(f"{BASE_URL}/items/{item_id}", auth=AUTH)
    print_response(response, f"GET Item {item_id}")

    # 4. Оновлення товару (PUT)
    update_data = {"price": 25.50, "size": "L"} # Змінилась ціна і розмір
    response = requests.put(f"{BASE_URL}/items/{item_id}", json=update_data, auth=AUTH)
    print_response(response, f"PUT Update Item {item_id}")

    # Перевірка оновлення
    requests.get(f"{BASE_URL}/items/{item_id}", auth=AUTH)

    # 5. Видалення товару (DELETE)
    response = requests.delete(f"{BASE_URL}/items/{item_id}", auth=AUTH)
    print_response(response, f"DELETE Item {item_id}")

    # 6. Перевірка видалення (Має бути 404)
    response = requests.get(f"{BASE_URL}/items/{item_id}", auth=AUTH)
    print_response(response, f"GET Item {item_id} (After Delete)")

if __name__ == "__main__":
    print("Starting Client Tests...\n")
    try:
        run_tests()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to server. Make sure 'server.py' is running.")
