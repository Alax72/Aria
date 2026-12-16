import asyncio, json, os
import websockets
import edge_tts
from config import VTUBE_HOST, VTUBE_PORT, VTUBE_TOKEN, VTUBE_MODEL_ID, TTS_VOICE
class VTuber:
    def __init__(self):
        self.ws = None
        self.connected = False
        self._tried = False
    async def connect(self):
        if self._tried: return
        self._tried = True
        try:
            uri = f"ws://{VTUBE_HOST}:{VTUBE_PORT}"
            self.ws = await asyncio.wait_for(websockets.connect(uri, max_size=None), timeout=3)
            await self.ws.send(json.dumps({"apiName":"VTubeStudioPublicAPI","apiVersion":"1.0",
                "requestID":"auth","messageType":"AuthenticationRequest",
                "data":{"pluginName":"AriaAI","pluginDeveloper":"local","authenticationToken":VTUBE_TOKEN}}))
            resp = json.loads(await asyncio.wait_for(self.ws.recv(), timeout=3))
            if resp.get("messageType")=="AuthenticationResponse" and resp["data"].get("authenticated"):
                self.connected = True
        except Exception:
            self.connected = False
    async def speak(self, text, play_audio=True):
        audio_path = "tmp_voice.mp3"
        try:
            await asyncio.wait_for(edge_tts.Communicate(text, TTS_VOICE).save(audio_path), timeout=10)
        except Exception:
            audio_path = None
        if play_audio and audio_path and os.path.exists(audio_path):
            if os.name == "nt":
                os.system(f'start /min wmplayer "{audio_path}"')
            else:
                os.system(f'ffplay -nodisp -autoexit -loglevel quiet "{audio_path}" &')
    def status(self):
        return "VTube Studio: conectado" if self.connected else "VTube Studio: fallback (voz + texto)"