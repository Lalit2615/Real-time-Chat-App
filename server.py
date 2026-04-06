import socket
import threading
import json

# === CONFIGURATION ===
HOST = '127.0.0.1' 
PORT = 5555

# Keep track of connected clients
# Dictionary format: {username: {"client": client_socket, "profile": {"status": "Available", "bio": ""}}}
clients_db = {}
# Just an array for fast broadcasting to everyone
clients = []

def broadcast(message_data, exclude_client=None):
    """Sends a message to everyone in the chat (Group Chat feature)."""
    encoded_message = json.dumps(message_data).encode('utf-8')
    for client in clients:
        if client != exclude_client:
            try:
                client.send(encoded_message)
            except:
                # If there's an issue, we'll let the disconnect handler deal with it
                pass

def handle_client(client):
    """Handles the connection for a single user, letting them chat and update profiles."""
    username = ""
    try:
        # 1. Wait for the user to send their initial profile setup (their username)
        initial_data = client.recv(1024).decode('utf-8')
        if not initial_data:
            return
            
        user_info = json.loads(initial_data)
        username = user_info.get("username", "Unknown")
        
        # Save them to our records with a default status
        clients_db[username] = {
            "client": client,
            "profile": {
                "status": "Available"
            }
        }
        clients.append(client)
        
        print(f"🌟 {username} has successfully joined the chat server!")
        
        # Alert everyone else that someone joined
        broadcast({"type": "system", "content": f"{username} joined the chat.", "sender": "Server"})
        
        # Send current user list to everyone so profiles update in the sidebars
        broadcast_user_list()
        
        # 2. Continually listen for messages from this friendly user
        while True:
            message = client.recv(1024).decode('utf-8')
            if not message:
                break
                
            data = json.loads(message)
            msg_type = data.get("type")
            
            if msg_type == "group_message":
                # Instant group messaging
                broadcast_data = {
                    "type": "group_message",
                    "sender": username,
                    "content": data["content"]
                }
                broadcast(broadcast_data, exclude_client=client)
                
            elif msg_type == "private_message":
                # Instant private messaging
                target_user = data.get("target")
                if target_user in clients_db:
                    target_client = clients_db[target_user]["client"]
                    private_data = {
                        "type": "private_message",
                        "sender": username,
                        "content": data["content"]
                    }
                    target_client.send(json.dumps(private_data).encode('utf-8'))
                    
            elif msg_type == "update_profile":
                # User changes their status
                status = data.get("status", "Available")
                clients_db[username]["profile"]["status"] = status
                # Let everyone know their status changed
                broadcast_user_list()
                
    except Exception as e:
        print(f"Oops! Something went wrong with {username}'s connection: {e}")
    finally:
        # 3. Clean up when the user leaves so the chat remains tidy
        if client in clients:
            clients.remove(client)
        if username in clients_db:
            del clients_db[username]
            broadcast({"type": "system", "content": f"{username} has quietly left the chat.", "sender": "Server"})
            broadcast_user_list()
        client.close()
        print(f"👋 {username} disconnected. We'll miss them!")

def broadcast_user_list():
    """Tells all clients who is currently online and what their profile status is."""
    users_info = {}
    for user, data in clients_db.items():
        users_info[user] = data["profile"]
        
    broadcast({"type": "user_list", "users": users_info})

def start_server():
    """Starts the chat server and waits for incoming friends."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"🚀 Real-Time Chat Server is up and running gracefully on {HOST}:{PORT}")
    print("Just sitting here waiting for chatty people to connect...\n")
    
    while True:
        client, address = server.accept()
        print(f"Connection incoming from {address}...")
        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()

if __name__ == "__main__":
    start_server()
