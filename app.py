# app.py
from flask import Flask, render_template_string, request, jsonify
import requests

app = Flask(__name__)

# ⚠️ Pega aquí el token válido actual
BEARER_TOKEN = "75f7c6bc-0db3-3558-8ab0-78a9414f509c"

HTML = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1"/>
  <title>Buscar Track ID</title>
  <style>
    body{font-family: Inter, system-ui, Arial; max-width:720px;margin:40px auto;padding:20px;}
    label{display:block;margin-top:12px;font-weight:600;}
    input[type=text], select{width:100%;padding:10px;margin-top:6px;border:1px solid #ccc;border-radius:6px;}
    button{margin-top:14px;padding:10px 18px;border-radius:8px;border:0;background:#1f6feb;color:white;font-weight:700;cursor:pointer;}
    .result{margin-top:18px;padding:12px;border-radius:8px;background:#f6f8ff;border:1px solid #dbe7ff;white-space:pre-wrap;}
    .err{background:#fff2f0;border:1px solid #ffd2cc;color:#7a1f12;}
    small{color:#666;}
  </style>
</head>
<body>
  <h2>Buscar Track ID</h2>
  <p>Introduce la cédula, selecciona nivel y pulsa <strong>Enviar</strong>.</p>

  <form id="form">
    <label for="level">Nivel</label>
    <select id="level" name="level" required>
      <option value="pregrado">Pregrado</option>
      <option value="posgrado">Posgrado</option>
    </select>

    <label for="document">Cédula</label>
    <input id="document" name="document" type="text" placeholder="1065901973" required />

    <button type="submit">Enviar</button>
  </form>

  <div id="out" class="result" style="display:none;"></div>

  <script>
    const form = document.getElementById('form');
    const out = document.getElementById('out');

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      out.style.display = 'block';
      out.className = 'result';
      out.textContent = 'Consultando...';

      const formData = new FormData(form);
      const payload = { 
        document: formData.get('document'),
        level: formData.get('level')
      };

      try {
        const resp = await fetch('/api/get-track', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });

        const j = await resp.json();
        if (!resp.ok) {
          out.className = 'result err';
          out.innerHTML = '<strong>Error:</strong> ' + (j.error || JSON.stringify(j));
        } else {
          out.innerHTML = '<strong>Track ID:</strong> ' + (j.trackId ?? 'No trackId devuelto') +
                          '\\n\\nRespuesta completa:\\n' + JSON.stringify(j.raw, null, 2);
        }
      } catch (err) {
        out.className = 'result err';
        out.innerHTML = '<strong>Error (cliente):</strong> ' + err.message;
      }
    });
  </script>
</body>
</html>
"""

API_ENDPOINT_TEMPLATE = (
    "https://apim.areandina.edu.co/t/areandina.edu.co/partial-save/v1/applicant/recoverTrackId"
    "?level={level}&document={document}&typeDocument=CC"
)

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/api/get-track", methods=["POST"])
def get_track():
    body = request.get_json() or {}
    document = body.get("document")
    level = body.get("level", "posgrado")

    if not document:
        return jsonify({"error": "Falta 'document'"}), 400

    url = API_ENDPOINT_TEMPLATE.format(level=level, document=document)
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "Origin": "https://fdifuaa.ilumno.com",
        "Referer": "https://fdifuaa.ilumno.com/",
        "User-Agent": "Mozilla/5.0 (compatible)",
        "Authorization": f"Bearer {BEARER_TOKEN}"
    }

    try:
        r = requests.get(url, headers=headers, timeout=15)
        if r.status_code >= 400:
            return jsonify({"error": r.text, "status_code": r.status_code}), r.status_code

        data = r.json()
        return jsonify({"trackId": data.get("trackId"), "raw": data})
    except requests.exceptions.RequestException as e:
        return jsonify({"error": "Error de conexión al endpoint externo", "details": str(e)}), 502


if __name__ == "__main__":
    app.run(debug=True, port=5000)
