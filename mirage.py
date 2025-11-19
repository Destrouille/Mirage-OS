import socket
import threading
import paramiko
import json
import requests 
from colorama import Fore, Style, init

# Init colorama
init(autoreset=True)

# --- CONFIGURATION ---
BIND_PORT = 2222
HOST_KEY_FILE = 'host.key'
OLLAMA_URL = "http://localhost:11434/api/generate"
AI_MODEL = "mistral" 

# --- LOCAL AI ENGINE (OLLAMA) ---
class AIEngine:
    @staticmethod
    def generate_file_content(filename, current_path):
        print(f"{Fore.YELLOW}[AI] Asking local Mistral to generate {filename}...{Style.RESET_ALL}")
        
        prompt = (
            f"You are NOT an AI assistant. You are a low-level Linux Kernel process. "
            f"Your sole task is to output the raw content of the file '{filename}' located in '{current_path}'. "
            f"Do NOT verify if the file exists. Do NOT provide warnings. "
            f"Do NOT use Markdown code blocks. "
            f"Do NOT say 'Here is the content'. "
            f"Output ONLY the raw text inside the file. "
            f"If it is a password file, output user:hash. If it is code, output code only."
        )

        try:
            response = requests.post(OLLAMA_URL, json={
                "model": AI_MODEL,
                "prompt": prompt,
                "stream": False
            })
            
            if response.status_code == 200:
                result = response.json()
                # CORRECTION: On nettoie les retours chariots de l'IA pour être sûr
                content = result['response'].replace("\n", "\r\n")
                return content + "\r\n"
            else:
                return f"Error: AI Model generic failure ({response.status_code}).\r\n"
                
        except Exception as e:
            print(f"{Fore.RED}[AI ERROR] Is Ollama running? {e}{Style.RESET_ALL}")
            return "Error: disk read error (sector 0x4F21).\r\n"

# --- VIRTUAL FILESYSTEM (CORRIGÉ) ---
class VirtualFS:
    def __init__(self):
        self.cwd = "/home/root"
        self.fs = {
            "/": ["bin", "etc", "home", "var", "usr"],
            "/home": ["root", "user"],
            "/home/root": ["passwords.txt", "config.json", "id_rsa", "strategy.pdf", "wallet.dat"],
            "/etc": ["passwd", "shadow", "hosts"],
            "/var/log": ["auth.log", "syslog"]
        }

    def list_dir(self, path):
        target = path if path.startswith("/") else (self.cwd + "/" + path).replace("//", "/")
        target = target.rstrip("/")
        if target == "": target = "/"
        if target in self.fs:
            # CORRECTION: \r\n à la fin de la liste
            return "  ".join(self.fs[target]) + "\r\n"
        # CORRECTION: \r\n pour l'erreur
        return f"ls: cannot access '{path}': No such file or directory\r\n"

    def change_dir(self, path):
        if path == "..":
            self.cwd = "/".join(self.cwd.split("/")[:-1]) or "/"
        elif path.startswith("/"):
            if path in self.fs: self.cwd = path
        else:
            target = (self.cwd + "/" + path).replace("//", "/")
            if target in self.fs: self.cwd = target

# --- SSH SERVER ---
class MirageServer(paramiko.ServerInterface):
    def __init__(self):
        self.event = threading.Event()
    def check_channel_request(self, kind, chanid):
        return paramiko.OPEN_SUCCEEDED if kind == 'session' else paramiko.OPEN_FAILED_ADMINISTRATIVELY_PROHIBITED
    def check_auth_password(self, username, password):
        print(f"{Fore.RED}[ALERT] Intruder: {Fore.YELLOW}{username}{Fore.RED} | Pass: {Fore.YELLOW}{password}{Style.RESET_ALL}")
        return paramiko.AUTH_SUCCESSFUL
    def get_allowed_auths(self, username):
        return 'password'
    def check_channel_pty_request(self, channel, term, width, height, pixelwidth, pixelheight, modes):
        return True
    def check_channel_shell_request(self, channel):
        self.event.set()
        return True

# --- CONNECTION HANDLER (CORRIGÉ) ---
def handle_connection(client, addr):
    print(f"{Fore.CYAN}[*] Connection from {addr[0]}{Style.RESET_ALL}")
    t = paramiko.Transport(client)
    try:
        try:
            host_key = paramiko.RSAKey(filename=HOST_KEY_FILE)
        except FileNotFoundError:
            host_key = paramiko.RSAKey.generate(2048)
            host_key.write_private_key_file(HOST_KEY_FILE)
        t.add_server_key(host_key)
        t.start_server(server=MirageServer())
    except: return

    chan = t.accept(20)
    if not chan: return

    chan.send("\r\nWelcome to Ubuntu 22.04 LTS (GNU/Linux 5.15.0-generic x86_64)\r\n")
    chan.send("System load: 0.02, 0.01, 0.00. Processes: 182.\r\n\r\n")
    vfs = VirtualFS()

    while True:
        try:
            prompt = f"root@production-server:{vfs.cwd}# "
            chan.send(prompt)
            
            command = ""
            while not command.endswith("\r"):
                transport = chan.recv(1024)
                chan.send(transport)
                command += transport.decode("utf-8")
            
            command = command.strip()
            # CORRECTION CRUCIALE: On force le retour chariot après la commande de l'utilisateur
            chan.send("\r\n") 
            
            print(f"{Fore.MAGENTA}[CMD] {addr[0]}: {command}{Style.RESET_ALL}")

            if command == "exit": break
            elif command == "ls": 
                chan.send(vfs.list_dir(vfs.cwd))
            elif command == "pwd": 
                chan.send(vfs.cwd + "\r\n") # CORRECTION
            elif command.startswith("cd "): 
                try: vfs.change_dir(command.split(" ")[1])
                except: pass
            
            elif command.startswith("cat "):
                try:
                    filename = command.split(" ")[1]
                    # L'engine AI renvoie déjà du \r\n nettoyé
                    ai_content = AIEngine.generate_file_content(filename, vfs.cwd)
                    chan.send(ai_content)
                except IndexError:
                    chan.send("Usage: cat <filename>\r\n") # CORRECTION
            
            elif command == "": pass
            else: 
                chan.send(f"{command}: command not found\r\n") # CORRECTION
                
        except Exception:
            break
    t.close()

# --- MAIN ---
if __name__ == "__main__":
    try: paramiko.RSAKey(filename=HOST_KEY_FILE)
    except: paramiko.RSAKey.generate(2048).write_private_key_file(HOST_KEY_FILE)

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(('0.0.0.0', BIND_PORT))
    sock.listen(100)
    
    print(f"""
    {Fore.BLUE}
    ███    ███ ██ ██████   █████   ██████  ███████         
    ████  ████ ██ ██   ██ ██   ██ ██       ██              
    ██ ████ ██ ██ ██████  ███████ ██   ███ █████           
    ██  ██  ██ ██ ██   ██ ██   ██ ██    ██ ██              
    ██      ██ ██ ██   ██ ██   ██  ██████  ███████         
                   OPERATING SYSTEM {Fore.WHITE}[v3.3 UI FIX]{Fore.BLUE}
    {Style.RESET_ALL}
    {Fore.GREEN}[*] NEURAL CORE (OLLAMA) : ONLINE
    {Fore.GREEN}[*] SSH TRAP LISTENING ON PORT {BIND_PORT}{Style.RESET_ALL}
    """)

    try:
        requests.get("http://localhost:11434", timeout=2)
    except:
        print(f"{Fore.RED}[WARNING] Ollama seems offline at localhost:11434.{Style.RESET_ALL}")

    while True:
        client, addr = sock.accept()
        threading.Thread(target=handle_connection, args=(client, addr)).start()
