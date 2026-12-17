import json, time, threading, asyncio, os, re, subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from brain import Brain
from persona import (
    current_mood,
    ESTADO,
    IDLE_STAGE_1_SECONDS,
    IDLE_STAGE_2_SECONDS,
)
import edge_tts
import pygame

VOZ = "pt-BR-FranciscaNeural"

brain = Brain()
last_activity = {"t": time.time()}
idle_queue = []
is_busy = {"v": False}
idle_stage = {"n": 0}
audio_lock = threading.Lock()

pygame.mixer.init()

def _limpar_texto(texto):
    t = texto.strip()
    t = re.sub(r'```.*?```', '', t, flags=re.S)
    t = re.sub(r'[`*_#>`~]', '', t).strip()
    return t

def _dividir_em_blocos(texto, max_chars=220):
    texto = re.sub(r'\s+', ' ', texto).strip()
    if not texto:
        return []
    frases = re.split(r'(?<=[.!?])\s+', texto)
    blocos, atual = [], ""
    for f in frases:
        if len(atual) + len(f) + 1 <= max_chars:
            atual = (atual + " " + f).strip()
        else:
            if atual:
                blocos.append(atual)
            if len(f) <= max_chars:
                atual = f
            else:
                for i in range(0, len(f), max_chars):
                    blocos.append(f[i:i+max_chars])
                atual = ""
    if atual:
        blocos.append(atual)
    return blocos

def _tocar_wav_windows(texto, caminho_wav="tmp_voice.wav"):
    ps_script = f'''
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$v = $s.GetInstalledVoices() | Where-Object {{ $_.VoiceInfo.Culture.Name -like "pt-BR*" -and $_.VoiceInfo.Gender -eq "Female" }} | Select-Object -First 1
if ($v) {{ $s.SelectVoice($v.VoiceInfo.Name) }}
$s.Rate = 2
$s.SetOutputToWaveFile("{caminho_wav}")
$s.Speak(@"
{texto}
"@)
$s.Dispose()
'''
    try:
        subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True, timeout=20)
        if os.path.exists(caminho_wav) and os.path.getsize(caminho_wav) > 1000:
            pygame.mixer.music.load(caminho_wav)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.05)
    except Exception as e:
        print("Erro no fallback Windows TTS:", e)

def _falar_bloco(bloco, caminho="tmp_voice.mp3"):
    async def _run():
        comm = edge_tts.Communicate(bloco, VOZ, rate="+15%")
        await comm.save(caminho)
    try:
        asyncio.run(asyncio.wait_for(_run(), timeout=15))
        if os.path.exists(caminho) and os.path.getsize(caminho) > 1000:
            pygame.mixer.music.load(caminho)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.05)
            return True
    except Exception as e:
        print("Edge TTS falhou no bloco:", e)
    _tocar_wav_windows(bloco)
    return False

def gerar_e_tocar(texto, caminho="tmp_voice.mp3"):
    texto_limpo = _limpar_texto(texto)
    if not texto_limpo:
        return
    blocos = _dividir_em_blocos(texto_limpo, max_chars=220)
    with audio_lock:
        for bloco in blocos:
            if not bloco.strip():
                continue
            try:
                if os.path.exists(caminho):
                    os.remove(caminho)
            except Exception:
                pass
            _falar_bloco(bloco, caminho)

def idle_loop():
    while True:
        time.sleep(5)
        if is_busy["v"]:
            continue
        elapsed = time.time() - last_activity["t"]

        if idle_stage["n"] == 0 and elapsed > IDLE_STAGE_1_SECONDS:
            line = brain.initiative(stage=1)
            idle_queue.append(line)
            gerar_e_tocar(line)
            idle_stage["n"] = 1
            last_activity["t"] = time.time()

        elif idle_stage["n"] == 1 and elapsed > IDLE_STAGE_2_SECONDS:
            line = brain.initiative(stage=2)
            idle_queue.append(line)
            gerar_e_tocar(line)
            idle_stage["n"] = 2
            last_activity["t"] = time.time()

threading.Thread(target=idle_loop, daemon=True).start()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args): pass

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            with open("chat.html", "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(data)
        elif self.path == "/api/status":
            self.send_json({
                "status": f"Humor: {current_mood()} | Estado: {ESTADO['emocao']}",
                "idle": idle_queue[:],
            })
            idle_queue.clear()
        elif self.path == "/api/tts.mp3":
            try:
                with open("tmp_voice.mp3", "rb") as f:
                    data = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "audio/mpeg")
                self.end_headers()
                self.wfile.write(data)
            except Exception:
                self.send_response(404); self.end_headers()
        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        if self.path == "/api/chat":
            is_busy["v"] = True
            idle_stage["n"] = 0
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            user_text = data.get("message", "")
            last_activity["t"] = time.time()
            try:
                reply = brain.chat(user_text)
            except Exception as e:
                reply = f"ERRO: {type(e).__name__}: {e}"
            threading.Thread(target=gerar_e_tocar, args=(reply,), daemon=True).start()
            is_busy["v"] = False
            last_activity["t"] = time.time()
            self.send_json({"reply": reply})
        elif self.path == "/api/initiative_audio":
            self.send_json({"ok": True})
        else:
            self.send_response(404); self.end_headers()

    def send_json(self, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(data)

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 7860), Handler).serve_forever()
