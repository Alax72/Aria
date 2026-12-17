from openai import OpenAI
from config import OLLAMA_URL, OLLAMA_MODEL
from memory import Memory
from persona import (
    system_prompt,
    idle_prompt_for_ai,
    idle_line,
    registrar_interacao,
    registrar_historico,
)

class Brain:
    def __init__(self):
        self.client = OpenAI(api_key="ollama", base_url=OLLAMA_URL)
        self.memory = Memory()
        self._last_idle = ""

    def chat(self, user_text):
        registrar_interacao(user_text)
        registrar_historico("Usuário", user_text)
        self.memory.add("user", user_text, 1.0)
        reply = self._generate()
        registrar_historico("Aria", reply)
        return reply

    def initiative(self, stage=1):
        try:
            messages = [
                {"role": "system", "content": system_prompt()},
                {"role": "user", "content": idle_prompt_for_ai(stage, self._last_idle)}
            ]
            resp = self.client.chat.completions.create(
                model=OLLAMA_MODEL,
                messages=messages,
                temperature=0.8,
            )
            line = (resp.choices[0].message.content or "").strip()
            if not line or len(line) > 120 or line == self._last_idle:
                line = idle_line(stage)
        except Exception:
            line = idle_line(stage)
        self._last_idle = line
        self.memory.add("assistant", line, 0.5)
        return line

    def _generate(self):
        history = self.memory.recall(limit=6)
        clean = []
        for m in history:
            if not clean or clean[-1]["content"] != m["content"]:
                clean.append(m)
        messages = [{"role": "system", "content": system_prompt()}]
        for m in clean:
            role = "assistant" if m["role"] in ("model", "assistant") else "user"
            messages.append({"role": role, "content": m["content"]})
        resp = self.client.chat.completions.create(
            model=OLLAMA_MODEL,
            messages=messages,
            temperature=0.6,
        )
        text = (resp.choices[0].message.content or "").strip() or "Hmm, não entendi. Pode repetir?"
        self.memory.add("assistant", text, 1.0)
        return text
