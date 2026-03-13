import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

class State:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return "OK record add"

    def get(self, key):
        with self.lock:
            if key in self.data:
                return f"DATA {self.data[key]}"
            return "ERROR invalid key"

    def remove(self, key):
        with self.lock:
            if key in self.data:
                del self.data[key]
                return "OK value deleted"
            return "ERROR invalid key"
    
    def list_items(self):
        with self.lock:
            if not self.data:
                return "DATA|"
            items = ",".join([f"{k}={v}" for k, v in self.data.items()])
            return f"DATA|{items}"
    
    def count_items(self):
        with self.lock:
            return f"DATA {len(self.data)}"
    
    def clear_all(self):
        with self.lock:
            self.data.clear()
        return "all data deleted"
    
    def update(self, key, value):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            self.data[key] = value
        return "Data updated"
    
    def pop_item(self, key):
        with self.lock:
            if key not in self.data:
                return "ERROR invalid key"
            value = self.data[key]
            del self.data[key]
            return f"Data {value}"

state = State()

def process_command(command):
    parts = command.split()
    if not parts:
        return "ERROR empty command"
    
    cmd = parts[0].upper()
    
    if cmd == "ADD":
        if len(parts) < 3:
            return "ERROR invalid params"
        key = parts[1]
        value = ' '.join(parts[2:])
        return state.add(key, value)
    
    elif cmd == "GET":
        if len(parts) != 2:
            return "ERROR invalid params"
        return state.get(parts[1])
    
    elif cmd == "REMOVE":
        if len(parts) != 2:
            return "ERROR invalid params"
        return state.remove(parts[1])
    
    elif cmd == "LIST":
        if len(parts) != 1:
            return "ERROR invalid params"
        return state.list_items()
    
    elif cmd == "COUNT":
        if len(parts) != 1:
            return "ERROR invalid params"
        return state.count_items()
    
    elif cmd == "CLEAR":
        if len(parts) != 1:
            return "ERROR invalid params"
        return state.clear_all()
    
    elif cmd == "UPDATE":
        if len(parts) < 3:
            return "ERROR invalid params"
        key = parts[1]
        value = ' '.join(parts[2:])
        return state.update(key, value)
    
    elif cmd == "POP":
        if len(parts) != 2:
            return "ERROR invalid params"
        return state.pop_item(parts[1])
    
    elif cmd == "QUIT":
        return "BYE"
    
    else:
        return "ERROR unknown command"

def handle_client(client_socket):
    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break

                command = data.decode('utf-8').strip()
                response = process_command(command)
                
                response_data = f"{len(response)} {response}".encode('utf-8')
                client_socket.sendall(response_data)
                
                if command.strip().upper() == "QUIT":
                    break

            except Exception as e:
                client_socket.sendall(f"Error: {str(e)}".encode('utf-8'))
                break

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            print(f"[SERVER] Connection from {addr}")
            threading.Thread(target=handle_client, args=(client_socket,)).start()

if __name__ == "__main__":
    start_server()
