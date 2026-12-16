import threading, time, webview
from servidor import Handler
from http.server import ThreadingHTTPServer

def run_server():
    ThreadingHTTPServer(("127.0.0.1", 7860), Handler).serve_forever()

threading.Thread(target=run_server, daemon=True).start()
time.sleep(1)

class Api:
    def minimize(self):
        try: webview.windows[0].minimize()
        except Exception: pass
    def close(self):
        try: webview.windows[0].destroy()
        except Exception: pass

if __name__ == "__main__":
    # Descobre o tamanho da tela para posicionar no canto inferior direito
    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        root.destroy()
    except Exception:
        sw, sh = 1920, 1080

    largura, altura = 410, 700
    x = sw - largura - 20
    y = sh - altura - 60

    window = webview.create_window(
        "Aria",
        "http://127.0.0.1:7860",
        width=largura,
        height=altura,
        x=x,
        y=y,
        resizable=False,
        frameless=True,
        easy_drag=True,
        js_api=Api()
    )
    webview.start(debug=False)