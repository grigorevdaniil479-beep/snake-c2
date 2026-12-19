# server.py — сервер, принимает данные и показывает панель
from flask import Flask, request, jsonify, render_template_string
import json, os

app = Flask(__name__)
DB = "devices.json"

def load():
    if os.path.exists(DB):
        return json.load(open(DB))
    return {}

def save(d):
    json.dump(d, open(DB, "w"), indent=2)

@app.route("/collect", methods=["POST"])
def collect():
    data = request.get_json(force=True, silent=True) or {}
    data["ip"] = request.remote_addr
    db = load()
    db[data.get("device_id", "unknown")] = data
    save(db)
    return jsonify({"ok": True})

@app.route("/")
def panel():
    db = load()
    rows = ""
    for did, d in db.items():
        rows += f"""
        <tr>
          <td>{did}</td>
          <td>{d.get('model','?')}</td>
          <td>{d.get('android','?')}</td>
          <td>{d.get('ip','?')}</td>
          <td>{d.get('lat','—')}, {d.get('lon','—')}</td>
        </tr>"""
    return render_template_string(f"""
    <html><head><meta charset="utf-8"><title>Panel</title>
    <style>body{{background:#111;color:#eee;font-family:system-ui;padding:16px}}
    table{{width:100%;border-collapse:collapse;margin-top:16px}}
    th,td{{border:1px solid #333;padding:8px;font-size:13px}}
    th{{background:#1a1a2e;color:#0ff}}</style></head>
    <body><h1>📡 Устройства ({len(db)})</h1>
    <table><tr><th>ID</th><th>Модель</th><th>Android</th><th>IP</th><th>Гео</th></tr>
    {rows}</table></body></html>""")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
