import os
import queue
import sys
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext

from dotenv import load_dotenv


base_path = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else __file__)
load_dotenv(os.path.join(base_path, ".env"))

from main import zelin_ai_server


class CalinChat:
    def __init__(self, root):
        self.root = root
        self.root.title("Calin AI")
        self.root.geometry("760x620")
        self.root.minsize(520, 420)
        self.historial = []
        self.respuestas = queue.Queue()

        self.root.configure(bg="#101827")

        titulo = tk.Label(
            root,
            text="Calin AI",
            bg="#101827",
            fg="#f8fafc",
            font=("Segoe UI", 20, "bold"),
        )
        titulo.pack(anchor="w", padx=20, pady=(18, 2))

        subtitulo = tk.Label(
            root,
            text="Tu asistente personal",
            bg="#101827",
            fg="#94a3b8",
            font=("Segoe UI", 10),
        )
        subtitulo.pack(anchor="w", padx=22, pady=(0, 12))

        self.conversacion = scrolledtext.ScrolledText(
            root,
            wrap=tk.WORD,
            state="disabled",
            bg="#172235",
            fg="#e2e8f0",
            insertbackground="#ffffff",
            font=("Segoe UI", 11),
            padx=14,
            pady=14,
            relief=tk.FLAT,
        )
        self.conversacion.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 12))

        entrada_frame = tk.Frame(root, bg="#101827")
        entrada_frame.pack(fill=tk.X, padx=20, pady=(0, 20))

        self.entrada = tk.Entry(
            entrada_frame,
            bg="#243248",
            fg="#f8fafc",
            insertbackground="#ffffff",
            font=("Segoe UI", 11),
            relief=tk.FLAT,
        )
        self.entrada.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=11, padx=(0, 10))
        self.entrada.bind("<Return>", self.enviar_evento)
        self.entrada.focus_set()

        self.boton = tk.Button(
            entrada_frame,
            text="Enviar",
            command=self.enviar_evento,
            bg="#38bdf8",
            fg="#082f49",
            activebackground="#7dd3fc",
            relief=tk.FLAT,
            font=("Segoe UI", 10, "bold"),
            padx=18,
            pady=8,
            cursor="hand2",
        )
        self.boton.pack(side=tk.RIGHT)

        self.mostrar_mensaje("Calin", "Listo para conversar contigo.")
        self.revisar_respuestas()

    def mostrar_mensaje(self, autor, texto):
        self.conversacion.configure(state="normal")
        self.conversacion.insert(tk.END, f"{autor}:\n{texto}\n\n")
        self.conversacion.configure(state="disabled")
        self.conversacion.see(tk.END)

    def enviar_evento(self, event=None):
        pregunta = self.entrada.get().strip()
        if not pregunta:
            return "break"

        self.entrada.delete(0, tk.END)
        self.mostrar_mensaje("Tú", pregunta)
        self.mostrar_mensaje("Calin", "Pensando...")
        self.boton.configure(state=tk.DISABLED)
        historial = self.historial[-10:]
        threading.Thread(
            target=self.generar_respuesta,
            args=(pregunta, historial),
            daemon=True,
        ).start()
        return "break"

    def generar_respuesta(self, pregunta, historial):
        try:
            respuesta = zelin_ai_server(pregunta, historial)
        except Exception as error:
            respuesta = f"No pude conectarme con el servicio de IA: {error}"
        self.respuestas.put((pregunta, respuesta))

    def revisar_respuestas(self):
        try:
            while True:
                pregunta, respuesta = self.respuestas.get_nowait()
                self.historial.extend([
                    {"rol": "Usuario", "contenido": pregunta},
                    {"rol": "Calin", "contenido": respuesta},
                ])
                self.conversacion.configure(state="normal")
                contenido = self.conversacion.get("1.0", tk.END)
                contenido = contenido.replace("Calin:\nPensando...\n\n", f"Calin:\n{respuesta}\n\n", 1)
                self.conversacion.delete("1.0", tk.END)
                self.conversacion.insert("1.0", contenido)
                self.conversacion.configure(state="disabled")
                self.conversacion.see(tk.END)
                self.boton.configure(state=tk.NORMAL)
                self.entrada.focus_set()
        except queue.Empty:
            pass
        self.root.after(100, self.revisar_respuestas)


if __name__ == "__main__":
    ventana = tk.Tk()
    CalinChat(ventana)
    ventana.mainloop()
