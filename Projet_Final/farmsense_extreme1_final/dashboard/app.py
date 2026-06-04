from flask import Flask, render_template, jsonify, request
import random, time, json, urllib.request, urllib.error

app = Flask(__name__)

# ── Sensor state ──────────────────────────────────────────────────────────────
latest_data = {
    "temperature":       25.0,
    "humidity":          50.0,
    "soil_moisture":     40.0,
    "timestamp":         time.time(),
    "irrigation":        "IRRIGATION OFF",
    "irrigation_report": ["En attente de donnees..."]
}

# ── Irrigation logic ──────────────────────────────────────────────────────────
def compute_irrigation(data):
    soil, temp, humidity = data["soil_moisture"], data["temperature"], data["humidity"]
    report = []
    if soil < 25:        report.append("Sol tres sec — critique")
    elif soil < 35:      report.append("Sol legerement sec")
    else:                report.append("Humidite du sol normale")
    if temp > 35:        report.append("Temperature trop elevee — risque de stress thermique")
    elif temp > 28:      report.append("Temperature chaude")
    else:                report.append("Temperature dans la norme")
    if humidity < 30:    report.append("Air tres sec")
    elif humidity < 50:  report.append("Humidite moderee")
    else:                report.append("Humidite de l'air bonne")
    if soil < 30 and humidity < 50:
        action = "IRRIGATION ON"
        report.append("Irrigation activee — sol sec + air sec")
    else:
        action = "IRRIGATION OFF"
        report.append("Pas d'irrigation necessaire")
    return action, report

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/data")
def data():
    global latest_data
    temp = round(random.uniform(20, 40), 2)
    hum  = round(random.uniform(30, 80), 2)
    soil = round(random.uniform(10, 70), 2)
    action, report = compute_irrigation({"temperature": temp, "humidity": hum, "soil_moisture": soil})
    latest_data = {
        "temperature": temp, "humidity": hum, "soil_moisture": soil,
        "timestamp": time.time(), "irrigation": action, "irrigation_report": report
    }
    return jsonify(latest_data)

# ── Chatbot via Groq ──────────────────────────────────────────────────────────
# Colle ta cle Groq ici (console.groq.com → API Keys → Create API Key)
GROQ_API_KEY = "GROQ_API_KEY"

@app.route("/chat", methods=["POST"])
def chat():
    body    = request.get_json(force=True)
    message = body.get("message", "")
    history = body.get("history", [])

    d = latest_data
    system_prompt = f"""Tu es FarmBot, un assistant agricole intelligent integre dans FarmSense.
Tu aides les agriculteurs avec leurs donnees de capteurs en temps reel.

DONNEES EN DIRECT:
- Temperature   : {d['temperature']} C
- Humidite air  : {d['humidity']} %
- Humidite sol  : {d['soil_moisture']} %
- Irrigation    : {d['irrigation']}
- Notes         : {'; '.join(d['irrigation_report'])}
- Heure         : {time.strftime('%H:%M:%S', time.localtime(d['timestamp']))}

Reponds avec les vraies valeurs. Sois pratique, clair, encourageant.
Reponds dans la langue de la question (francais ou anglais)."""

    messages = [{"role": "system", "content": system_prompt}]
    for m in history[-10:]:
        messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": message})

    payload = json.dumps({
        "model":      "llama-3.3-70b-versatile",
        "max_tokens": 1000,
        "messages":   messages
    }).encode("utf-8")

    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=payload,
        headers={
            "Content-Type":  "application/json",
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "User-Agent":    "FarmSense/1.0",
            "Accept":        "application/json",
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            reply  = result["choices"][0]["message"]["content"]
            return jsonify({"reply": reply})

    except urllib.error.HTTPError as e:
        code     = e.code
        err_body = e.read().decode("utf-8", errors="replace")

        if code == 401:
            return jsonify({"reply": "❌ Cle Groq invalide. Va sur console.groq.com, cree une cle API et colle-la dans app.py ligne GROQ_API_KEY."}), 200
        if code == 429:
            return jsonify({"reply": "⏳ Trop de requetes envoyees. Attends 10 secondes et reessaie."}), 200
        if code == 400:
            return jsonify({"reply": "⚠️ Requete incorrecte envoyee a Groq. Recharge la page et reessaie."}), 200

        return jsonify({"reply": f"⚠️ Erreur Groq (code {code}). Detail: {err_body[:150]}"}), 200

    except urllib.error.URLError as e:
        return jsonify({"reply": f"⚠️ Impossible de joindre Groq. Verifie ta connexion internet. Detail: {str(e.reason)[:100]}"}), 200

    except Exception as e:
        return jsonify({"reply": f"⚠️ Erreur inattendue: {str(e)[:150]}"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=8000)
