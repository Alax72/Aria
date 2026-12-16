import os
from dotenv import load_dotenv
load_dotenv(override=True)

OLLAMA_URL = 'http://127.0.0.1:11434/v1'
OLLAMA_MODEL = 'llama3.2'

VTUBE_HOST = os.getenv('VTUBE_STUDIO_HOST', '127.0.0.1')
VTUBE_PORT = int(os.getenv('VTUBE_STUDIO_PORT', '8001'))
VTUBE_TOKEN = os.getenv('VTUBE_STUDIO_TOKEN', '')
VTUBE_MODEL_ID = os.getenv('VTUBE_STUDIO_MODEL_ID', '')
TTS_VOICE = os.getenv('TTS_VOICE', 'pt-BR-FranciscaNeural')
DB_PATH = 'memory.db'
PATCH_DIR = 'patches'
IDLE_SECONDS = 25
FORGET_HALF_LIFE_DAYS = 7
GRADIO_PORT = 7860