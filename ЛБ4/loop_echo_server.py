import socket

HOST = '127.0.0.1'
PORT = 65432

def start_loop_server():
    print(f"[*] Запуск постоянного сервера на {HOST}:{PORT}")
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        # Опция SO_REUSEADDR позволяет повторно использовать порт сразу после остановки сервера,
        # чтобы избежать ошибки "Address already in use" при перезапуске.
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        s.bind((HOST, PORT))
        s.listen()
        
        print("[*] Сервер запущен и работает в бесконечном цикле.")
        
        try:
            while True:
                print("\n[*] Ожидание нового клиента...")
                conn, addr = s.accept()
                
                with conn:
                    print(f"[+] Клиент подключился: {addr}")
                    while True:
                        data = conn.recv(1024)
                        if not data:
                            print(f"[-] Клиент {addr} отключился.")
                            break
                        
                        received_text = data.decode('utf-8')
                        print(f"    [Received]: {received_text}")
                        
                        conn.sendall(data)
        except KeyboardInterrupt:
            print("\n[!] Сервер остановлен вручную (Ctrl+C).")

if __name__ == "__main__":
    start_loop_server()
