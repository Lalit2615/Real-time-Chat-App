import socket
import threading
import json
import tkinter as tk
from tkinter import simpledialog, messagebox, ttk

# === CONFIGURATION ===
HOST = '127.0.0.1'
PORT = 5555

class ChatApplication:
    def __init__(self, root):
        self.root = root
        self.root.title("ClassicChat - Instant Messaging")
        self.root.geometry("850x650")
        self.root.configure(bg="#f4f5f7") # Elegant, soft light gray background
        
        self.username = ""
        self.client_socket = None
        
        self.setup_ui()
        self.ask_username_and_connect()

    def setup_ui(self):
        """Sets up a classic, clean, and elegant user interface."""
        # Use classic, highly readable fonts
        self.font_main = ("Georgia", 11)
        self.font_bold = ("Georgia", 11, "bold")
        self.font_title = ("Georgia", 14, "bold")
        
        # Style configuration for a truly classic ttk look
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background="#f4f5f7")
        style.configure("TLabel", background="#f4f5f7", font=self.font_main)
        
        # --- LEFT PANEL: Profiles & Users ---
        self.left_panel = tk.Frame(self.root, width=220, bg="#e0e4e8", padx=10, pady=10)
        self.left_panel.pack(side=tk.LEFT, fill=tk.Y)
        
        tk.Label(self.left_panel, text="Online Friends", font=self.font_title, bg="#e0e4e8", fg="#2c3e50").pack(pady=(0, 10))
        
        # Listbox to gracefully display connected users and their statuses
        self.user_listbox = tk.Listbox(
            self.left_panel, font=("Arial", 10), bg="#ffffff", fg="#333333", 
            selectbackground="#8daabf", relief=tk.FLAT, borderwidth=1, highlightthickness=1
        )
        self.user_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        self.user_listbox.bind("<<ListboxSelect>>", self.on_user_select)
        
        # Profile Section (Update Status)
        tk.Label(self.left_panel, text="My Status:", font=self.font_bold, bg="#e0e4e8", fg="#2c3e50").pack(pady=(15, 5))
        self.status_var = tk.StringVar()
        self.status_combo = ttk.Combobox(self.left_panel, textvariable=self.status_var, values=["Available", "Busy", "Idle", "Do Not Disturb"], state="readonly")
        self.status_combo.set("Available")
        self.status_combo.pack(fill=tk.X, pady=5)
        self.status_combo.bind("<<ComboboxSelected>>", self.update_profile_status)
        
        # --- RIGHT PANEL: Chat Area ---
        self.right_panel = tk.Frame(self.root, bg="#ffffff", padx=15, pady=15)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Chat History Display
        self.chat_display = tk.Text(
            self.right_panel, font=self.font_main, bg="#ffffff", fg="#2c3e50", 
            wrap=tk.WORD, state=tk.DISABLED, relief=tk.FLAT, selectbackground="#d1dde6"
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Tags for colored text and elegant chat differentiation
        self.chat_display.tag_config("system", foreground="#95a5a6", font=("Georgia", 10, "italic"))
        self.chat_display.tag_config("me", foreground="#34495e", font=self.font_bold)
        self.chat_display.tag_config("other", foreground="#2980b9", font=self.font_bold)
        self.chat_display.tag_config("private", foreground="#8e44ad", font=self.font_bold)
        self.chat_display.tag_config("message", foreground="#2c3e50")
        
        # Message input area at the bottom
        self.input_frame = tk.Frame(self.right_panel, bg="#ffffff", pady=10)
        self.input_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.message_input = tk.Entry(
            self.input_frame, font=("Arial", 11), bg="#fcfcfc", relief=tk.SOLID, 
            borderwidth=1, insertbackground="#2c3e50", fg="#333"
        )
        self.message_input.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 10))
        self.message_input.bind("<Return>", lambda event: self.send_message())
        
        # Classic Send Button
        self.send_button = tk.Button(
            self.input_frame, text="Send", font=("Arial", 10, "bold"), 
            bg="#5e7d99", fg="white", relief=tk.FLAT, padx=20, cursor="hand2", 
            command=self.send_message
        )
        self.send_button.pack(side=tk.RIGHT, ipady=4)
        
        # Current Chat Mode Label
        self.chat_mode_label = tk.Label(self.right_panel, text="Speaking to: Group Chat", font=("Arial", 9, "italic"), bg="#ffffff", fg="#7f8c8d")
        self.chat_mode_label.pack(side=tk.BOTTOM, anchor="w", pady=(0, 5))

        self.target_user = None # None means we are in Group Chat mode
        
    def ask_username_and_connect(self):
        """Warmly prompts the user for their name and connects to the server."""
        self.root.update()
        self.username = simpledialog.askstring("Welcome to ClassicChat", "Please enter your beautifully unique name:", parent=self.root)
        
        if not self.username:
            self.root.destroy()
            return
            
        # Time to Connect to our Real-Time Server!
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((HOST, PORT))
            
            # Send initial profile setup so friends know who we are
            initial_data = {"username": self.username}
            self.client_socket.send(json.dumps(initial_data).encode('utf-8'))
            
            # Start a gentle background process to listen for messages
            threading.Thread(target=self.receive_messages, daemon=True).start()
            
            self.root.title(f"ClassicChat - Logged in as {self.username}")
            self.display_message("System", "Welcome to the lounge! Start typing to converse with the group.", "system")
            
        except Exception as e:
            messagebox.showerror("Connection Error", f"Oops! Could not connect to the chat server. Is it running?\n\nDetails: {e}")
            self.root.destroy()

    def update_profile_status(self, event=None):
        """Quietly updates the server with our new online status."""
        status = self.status_var.get()
        data = {
            "type": "update_profile",
            "status": status
        }
        self.send_raw(data)
        
    def on_user_select(self, event):
        """When the user elegantly clicks on a friend's name in the sidebar."""
        selection = self.user_listbox.curselection()
        if not selection:
            return
            
        selected_text = self.user_listbox.get(selection[0])
        # Format is "Username [Status]" so we parse it delicately
        username = selected_text.split(" [")[0]
        
        if username == self.username:
            self.target_user = None
            self.chat_mode_label.config(text="Speaking to: Group Chat")
        else:
            self.target_user = username
            self.chat_mode_label.config(text=f"Sending a private whisper to: {self.target_user}")
            # Deselect the item so it looks clean
            self.user_listbox.selection_clear(0, tk.END)

    def send_raw(self, data_dict):
        """Helper tool to encode our thoughts and send them through the internet."""
        try:
            self.client_socket.send(json.dumps(data_dict).encode('utf-8'))
        except Exception as e:
            print(f"Error sending data: {e}")

    def send_message(self):
        """Gathers the typed message and sends it as Group or Private chat."""
        content = self.message_input.get().strip()
        if not content:
            return
            
        if self.target_user:
            # We are sliding into a private message
            data = {
                "type": "private_message",
                "target": self.target_user,
                "content": content
            }
            self.send_raw(data)
            self.display_message("You", f"(To {self.target_user}): {content}", "me")
        else:
            # We are broadcasting to the Group Chat
            data = {
                "type": "group_message",
                "content": content
            }
            self.send_raw(data)
            self.display_message("You", content, "me")
            
        self.message_input.delete(0, tk.END)

    def display_message(self, sender, content, tag="other"):
        """Elegantly posts a message into the main historical chat display."""
        self.chat_display.config(state=tk.NORMAL)
        
        if tag == "system":
            self.chat_display.insert(tk.END, f"\n{content}\n", tag)
        else:
            self.chat_display.insert(tk.END, f"\n{sender}: ", tag)
            self.chat_display.insert(tk.END, f"{content}", "message")
            
        self.chat_display.config(state=tk.DISABLED)
        # Gently gracefully scroll to the bottom
        self.chat_display.see(tk.END)

    def receive_messages(self):
        """A background watcher that constantly listens for incoming data."""
        while True:
            try:
                message = self.client_socket.recv(1024).decode('utf-8')
                if not message:
                    break
                    
                data = json.loads(message)
                msg_type = data.get("type")
                
                if msg_type == "system":
                    self.display_message("System", data.get("content"), "system")
                elif msg_type == "group_message":
                    self.display_message(data.get("sender"), data.get("content"), "other")
                elif msg_type == "private_message":
                    self.display_message(f"{data.get('sender')} whispers", data.get("content"), "private")
                elif msg_type == "user_list":
                    self.update_user_list(data.get("users", {}))
                    
            except Exception as e:
                print(f"Lost connection to the comforting safety of the server: {e}")
                self.client_socket.close()
                break

    def update_user_list(self, users):
        """Notifies the UI thread that the roster of friends has changed."""
        self.root.after(0, self._update_user_list_ui, users)
        
    def _update_user_list_ui(self, users):
        self.user_listbox.delete(0, tk.END)
        
        # Always gracefully place our own name first
        our_status = users.get(self.username, {}).get("status", "Available") if self.username in users else "Available"
        self.user_listbox.insert(tk.END, f"{self.username} [{our_status}] (You)")
        
        # Add everyone else in the digital room
        for user, profile in users.items():
            if user != self.username:
                status = profile.get("status", "Available")
                self.user_listbox.insert(tk.END, f"{user} [{status}]")

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatApplication(root)
    root.mainloop()
