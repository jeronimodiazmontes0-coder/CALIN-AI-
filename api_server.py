import os

from flask import Flask, jsonify, request

from main import zelin_ai_server


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Envía un objeto JSON válido."}), 400

    message = data.get("message")
    history = data.get("history", [])
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "El mensaje no puede estar vacío."}), 400
    if not isinstance(history, list):
        return jsonify({"error": "El historial no tiene un formato válido."}), 400

    safe_history = []
    for item in history[-10:]:
        if not isinstance(item, dict):
            continue
        role = item.get("rol")
        content = item.get("contenido")
        if isinstance(role, str) and isinstance(content, str):
            safe_history.append({"rol": role[:40], "contenido": content[:4000]})

    try:
        answer = zelin_ai_server(message.strip()[:4000], safe_history)
        return jsonify({"answer": answer})
    except Exception:
        app.logger.exception("Error procesando el mensaje del chat")
        return jsonify({"error": "No se pudo procesar el mensaje."}), 502


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("CALIN_PORT", "5000")),
        debug=False,
    )