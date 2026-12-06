import asyncio
import os
import tempfile
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import edge_tts

app = Flask(__name__)
CORS(app)

ALLOWED_VOICES = {"my-MM-ThihaNeural", "my-MM-NilarNeural"}

@app.get("/health")
def health():
    return jsonify({"ok": True, "service": "Double N Edge-TTS Python Server"})

@app.post("/api/tts")
def generate_tts():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text", "")).strip()
    if not text:
        return jsonify({"error": "Text is required"}), 400

    voice = data.get("voice", "my-MM-ThihaNeural")
    if voice not in ALLOWED_VOICES:
        voice = "my-MM-ThihaNeural"

    rate = str(data.get("rate", "+15%")).strip() or "+15%"
    if not rate.startswith(("+", "-")):
        rate = "+" + rate

    pitch = str(data.get("pitch", "+0Hz")).strip() or "+0Hz"
    if pitch == "0Hz" or not pitch.startswith(("+", "-")):
        pitch = "+" + pitch

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tmp_path = tmp.name
    tmp.close()

    try:
        async def _run():
            communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
            await communicate.save(tmp_path)

        asyncio.run(_run())
        return send_file(tmp_path, mimetype="audio/mpeg", as_attachment=False)
    except Exception as e:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
