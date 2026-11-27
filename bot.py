import os
import base64
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import requests
from telethon import TelegramClient, events

# Credenciais via variáveis de ambiente
API_ID = int(os.environ.get("API_ID", "32552321"))
API_HASH = os.environ.get("API_HASH", "45bcb903e090b0c8d1c483932ac32957")
TOPICO_NTFY = os.environ.get("TOPICO_NTFY", "promos_matheus_2304")
SESSION_BASE64 = os.environ.get("SESSION_BASE64", "")

# Reconstrói o arquivo .session na nuvem se a variável existir
if SESSION_BASE64:
    with open("sessao_monitor.session", "wb") as f:
        f.write(base64.b64decode(SESSION_BASE64))

CANAIS_ALVO = [
    "ctofertas",
    "gtOFERTAS",
    "boletando_tudo",
    "boletando_tvs",
    "boletando",
    "achadosdotb",
]

PALAVRAS_CHAVE = ["tv", "televisão", "televisao", "oled", "qled", "smart tv", "polegadas"]
PALAVRAS_IGNORAR = ["suporte", "controle remoto", "cabo", "antena", "rack", "painel", "tv box", "fire tv"]

client = TelegramClient("sessao_monitor", API_ID, API_HASH)

def enviar_notificacao(nome_canal, texto_oferta):
    requests.post(
        f"https://ntfy.sh/{TOPICO_NTFY}",
        data=texto_oferta.encode("utf-8"),
        headers={
            "Title": f"TV em @{nome_canal}",
            "Priority": "high",
            "Tags": "tv,money_with_wings"
        }
    )

@client.on(events.NewMessage(chats=CANAIS_ALVO))
async def handler(event):
    mensagem = event.raw_text
    if not mensagem:
        return

    texto_min = mensagem.lower()
    tem_palavra_chave = any(palavra in texto_min for palavra in PALAVRAS_CHAVE)
    tem_palavra_proibida = any(ignorar in texto_min for ignorar in PALAVRAS_IGNORAR)

    if tem_palavra_chave and not tem_palavra_proibida:
        chat = await event.get_chat()
        nome_canal = getattr(chat, "username", "Canal")
        print(f"[ALERTA] Oferta encontrada em @{nome_canal}!")
        enviar_notificacao(nome_canal, mensagem)

# Mini servidor para passar no Health Check do Koyeb
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")
    def log_message(self, format, *args):
        pass

threading.Thread(
    target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8000))), HealthCheckHandler).serve_forever(),
    daemon=True
).start()

print("Conectando ao Telegram...")
client.start()
print("Monitorando os 6 canais na nuvem!")
client.run_until_disconnected()
