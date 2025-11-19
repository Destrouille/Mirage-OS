# 🛡️ MIRAGE-OS: AI-Powered SSH Honeypot

> **"Don't just block the attacker. Confuse them."**

![Python](https://img.shields.io/badge/Python-3.9%2B-blue) ![License](https://img.shields.io/badge/License-MIT-green) ![AI](https://img.shields.io/badge/AI-Ollama%20Local-orange)

## 📜 Overview

**Mirage-OS** is a high-interaction SSH honeypot written in Python. Unlike traditional honeypots that use static files systems, Mirage-OS leverages **Generative AI (LLMs)** to generate file contents dynamically.

When an attacker breaches the system and attempts to read a file (e.g., `cat passwords.txt` or `cat strategy.pdf`), the system queries a local AI model (Ollama/Mistral) to hallucinate realistic content on the fly. This creates an infinite landscape that wastes the attacker's time and pollutes their exfiltrated data with convincing fakes.

## ✨ Key Features

* **🧠 AI-Generated Content:** Files don't exist until they are requested. The AI generates SQL dumps, code, config files, and logs in real-time.
* **🔓 Open Door Policy:** Accepts *any* SSH credentials, logging the username and password attempted by the attacker.
* **🕵️ Real-Time Monitoring:** The defender sees every keystroke and command entered by the intruder in a dedicated console.
* **⚡ Local Processing:** Uses Ollama (Mistral/Llama) locally. No data is sent to the cloud; completely stealthy and free.
* **🎨 Immersive UI:** Includes a simulated Ubuntu file system and "stairs-effect" correction for raw SSH sockets.

## 🛠️ Architecture

[ Attacker (SSH Client) ] 
        ⬇️
[ MIRAGE-OS (Python Script) ] <===> [ OLLAMA (Local AI API) ]
        ⬇️
[ Defender Console (Logs) ]

## 🚀 Installation

### Prerequisites
1.  **Python 3.x** installed.
2.  **Ollama** installed and running locally (https://ollama.com).

### Setup

1.  **Clone the repository**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/mirage-os.git](https://github.com/YOUR_USERNAME/mirage-os.git)
    cd mirage-os
    ```

2.  **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Prepare the AI Model**
    Make sure Ollama is running and pull a lightweight model (like Mistral):
    ```bash
    ollama pull mistral
    ```

## 🕹️ Usage

1.  **Start the Honeypot (Defender View)**
    Run the script with sudo privileges (to bind ports if needed, though 2222 is default).
    ```bash
    python3 mirage.py
    ```

2.  **Simulate an Attack (Attacker View)**
    From another terminal or machine:
    ```bash
    ssh root@localhost -p 2222
    ```
    *(Password: Any string will work)*

3.  **Watch the Hallucinations**
    Once inside as root, try:
    ```bash
    ls
    cat passwords.txt
    cat nuclear_codes.json
    cat my_secret_diary.txt
    ```

## 📸 Screenshots

*(Add your screenshots here. Pro-tip: Use the ones you uploaded in the chat!)*

## ⚠️ Disclaimer

This tool is for **educational and defensive research purposes only**. 
* Do not run this on a critical production server without proper isolation (Docker/VM).
* The author is not responsible for any misuse of this code.

## 🤝 Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## 📝 License

[MIT](https://choosealicense.com/licenses/mit/)
