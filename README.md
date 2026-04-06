# ClassicChat - Real-Time Python Chat Application

ClassicChat is an elegant, lightweight, real-time chat application built entirely using Python's standard libraries. This project uses the `socket` library for network communication and `tkinter` to provide a classic, clean, and user-friendly graphical interface.

## Features
- **Group Chatting**: Broadcast your messages to everybody in the server room instantly.
- **Private Whispers**: Select a specific user from your online friends list to send them a private direct message.
- **Dynamic Online Status**: Update your status (e.g., Available, Busy, Idle, Do Not Disturb), which instantly updates for all connected users.
- **Real-Time Client Tracking**: Server continuously monitors user connections, displaying up-to-date lists to every client.
- **Clean UI**: Beautifully simplistic, traditional graphical interface highlighting ease of use.

## Prerequisites
- Python 3.x
- No external module installations required! (All required libraries (`socket`, `threading`, `json`, `tkinter`) are part of the Python Standard Library).

## Installation

1. **Clone the repository** to your local machine:
   ```bash
   git clone https://github.com/your-username/ClassicChat.git
   ```
2. Navigate into the folder:
   ```bash
   cd ClassicChat
   ```

## How to Run

You need at least one server running, and then you can connect as many clients as you want.

### 1. Start the Server
Start by launching the central chat server. It will listen on `127.0.0.1` port `5555` by default.
```bash
python server.py
```
*Note: Make sure to leave the server's terminal window open.*

### 2. Launch the Client(s)
Open a new terminal window and run the client script.
```bash
python client.py
```
- A prompt will immediately ask for your username.
- You can run this command multiple times in separate terminal windows to simulate multiple users talking.

## Running on a Native Network
By default, the server and clients are configured to run completely on your local loopback address (`127.0.0.1`). 

If you want to host the server for others on your local WiFi network:
1. Find your hosting computer's IPv4 address (e.g., `192.168.1.5`).
2. Open both `server.py` and `client.py`.
3. Change the variable `HOST = '127.0.0.1'` to `HOST = '192.168.1.5'`.
4. Restart the server and have your friends run the client script!

## License
MIT License
