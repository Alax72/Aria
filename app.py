import time, threading
import gradio as gr
from brain import Brain
from vtuber import VTuber
from persona import idle_line, current_mood
from config import IDLE_SECONDS, GRADIO_PORT

brain = Brain()
vt = VTuber()
last_activity = {"t": time.time()}
idle_queue = []

def respond(user_text, history):
    history = history or []
    if not user_text.strip():
        return history, ""
    last_activity["t"] = time.time()
    try:
        reply = brain.chat(user_text)
    except Exception as e:
        reply = f"ERRO NA IA: {type(e).__name__}: {e}"
    history.append({"role": "user", "content": user_text})
    history.append({"role": "assistant", "content": reply})
    last_activity["t"] = time.time()
    return history, ""

def status_text():
    return f"Humor: {current_mood()} | {vt.status()}"

def idle_loop():
    while True:
        time.sleep(5)
        if time.time() - last_activity["t"] > IDLE_SECONDS:
            line = idle_line()
            brain.initiative(line)
            last_activity["t"] = time.time()
            idle_queue.append(line)

threading.Thread(target=idle_loop, daemon=True).start()

def poll_idle(history):
    history = history or []
    if idle_queue:
        history.append({"role": "assistant", "content": idle_queue.pop(0)})
    return history

CSS = """
body, .gradio-container {
    background: linear-gradient(135deg, #0a0f1d 0%, #05070e 100%) !important;
    color: #e6f1ff !important;
    font-family: 'Segoe UI', sans-serif !important;
}
#header {
    background: linear-gradient(90deg, #0044ff 0%, #001a66 100%) !important;
    color: #ffffff !important;
    padding: 16px 24px !important;
    border-radius: 12px !important;
    text-align: center !important;
    font-size: 22px !important;
    font-weight: bold !important;
    margin-bottom: 12px !important;
}
.chatbot {
    background: #0d1426 !important;
    border: 1px solid #1e3a8a !important;
    border-radius: 12px !important;
}
textarea {
    background: #0d1426 !important;
    color: #ffffff !important;
    border: 1px solid #1e3a8a !important;
    border-radius: 8px !important;
}
button {
    background: linear-gradient(90deg, #0055ff, #0033cc) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: bold !important;
}
#status-box {
    background: #0b1222 !important;
    border: 1px solid #1e3a8a !important;
    border-radius: 8px !important;
    color: #66b2ff !important;
}
"""

app = gr.Blocks(title="Aria - VTuber IA", css=CSS)
with app:
    gr.HTML("<div id='header'>ARIA — VTuber de IA para Estudos e Conversa</div>")
    with gr.Row():
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(label="Chat", height=500)
        with gr.Column(scale=1):
            status = gr.Textbox(label="Status", value=status_text(), interactive=False, elem_id="status-box")
    with gr.Row():
        msg = gr.Textbox(label="Você", placeholder="Digite sua mensagem...", scale=4)
        send = gr.Button("Enviar", scale=1)
    timer = gr.Timer(3)
    send.click(respond, inputs=[msg, chatbot], outputs=[chatbot, msg])
    msg.submit(respond, inputs=[msg, chatbot], outputs=[chatbot, msg])
    timer.tick(poll_idle, inputs=[chatbot], outputs=[chatbot])
    timer.tick(status_text, outputs=[status])

if __name__ == "__main__":
    app.launch(server_port=GRADIO_PORT, inbrowser=True)