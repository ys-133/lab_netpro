import socket

# Конфигурация
HOST = '127.0.0.1'  # Standard loopback interface address (localhost)
PORT = 65432        # Port to listen on (non-privileged ports are > 1023)

def start_server():
    print(f"[*] Запуск простого сервера на {HOST}:{PORT}")
    
    # Создаем сокет (IPv4, TCP)
    # AF_INET указывает на использование IPv4
    # SOCK_STREAM указывает на использование TCP
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        # Привязываем сокет к адресу и порту
        s.bind((HOST, PORT))
        
        # Переводим сокет в режим прослушивания
        s.listen()
        print("[*] Сервер ожидает соединения...")
        
        # accept() блокирует выполнение и ждет входящего подключения
        # Возвращает новый объект сокета (conn) и адрес клиента (addr)
        conn, addr = s.accept()
        
        with conn:
            print(f"[+] Подключен клиент: {addr}")
            while True:
                # Получаем данные (буфер 1024 байта)
                data = conn.recv(1024)
                if not data:
                    break
                print(f"[<] Получено: {data.decode('utf-8')}")
                
                # Отправляем данные обратно (Echo)
                conn.sendall(data)
                print(f"[>] Отправлено обратно: {data.decode('utf-8')}")
        
        print("[*] Соединение закрыто. Сервер завершает работу.")

if __name__ == "__main__":
    start_server()
