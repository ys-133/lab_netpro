import socket
import sys

# Конфигурация (должна совпадать с сервером)
HOST = '127.0.0.1'
PORT = 65432

def start_client(message):
    print(f"[*] Подключение к серверу {HOST}:{PORT}")
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((HOST, PORT))
            
            # Кодируем строку в байты и отправляем
            s.sendall(message.encode('utf-8'))
            print(f"[>] Отправлено: {message}")
            
            # Ждем ответа от сервера
            data = s.recv(1024)
            
        print(f"[<] Получено от сервера: {data.decode('utf-8')}")
        
    except ConnectionRefusedError:
        print("[!] Не удалось подключиться. Убедитесь, что сервер запущен.")

if __name__ == "__main__":
    # Можно передать сообщение как аргумент командной строки, иначе дефолтное
    msg = sys.argv[1] if len(sys.argv) > 1 else "Привет, Сервер!"
    start_client(msg)
