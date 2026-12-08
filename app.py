from datetime import datetime
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

HORARIOS_BASE = ["09:00", "10:00", "11:00", "12:00", "14:00", "15:00", "16:00", "17:00"]
TURNOS_RESERVADOS = {}

HTML_CHAT = """
<!doctype html>
<html lang="es">
<head><meta charset="utf-8"><title>Bot Turnos</title></head>
<body style="font-family:sans-serif;max-width:520px;margin:40px auto;">
  <h3>Prueba Bot de Turnos</h3>
  <div id="log" style="border:1px solid #ccc;padding:12px;height:260px;overflow-y:auto;margin-bottom:10px;"></div>
  <input id="fecha" type="date" value="2026-12-10">
  <input id="hora" placeholder="Hora (ej: 11:00)" style="width:120px;">
  <input id="cliente" placeholder="Nombre" style="width:120px;"><br><br>
  <input id="msg" placeholder="Escribí: horarios o reservar turno" style="width:72%;">
  <button onclick="enviar()">Enviar</button>
  <script>
    async function enviar() {
      const payload = {
        mensaje: document.getElementById('msg').value,
        fecha: document.getElementById('fecha').value,
        hora: document.getElementById('hora').value,
        cliente: document.getElementById('cliente').value
      };
      const log = document.getElementById('log');
      log.innerHTML += `<p><b>Vos:</b> ${payload.mensaje} (${payload.fecha} ${payload.hora})</p>`;
      const r = await fetch('/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload)
      });
      const data = await r.json();
      log.innerHTML += `<p><b>Bot:</b> ${data.respuesta}</p>`;
      log.scrollTop = log.scrollHeight;
    }
  </script>
</body>
</html>
"""

def horarios_libres(fecha: str) -> list[str]:
    ocupados = {t["hora"] for t in TURNOS_RESERVADOS.get(fecha, [])}
    return [h for h in HORARIOS_BASE if h not in ocupados]

@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_CHAT)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    mensaje = (data.get("mensaje") or "").strip().lower()
    fecha = data.get("fecha") or datetime.now().strftime("%Y-%m-%d")
    hora = (data.get("hora") or "").strip()
    cliente = (data.get("cliente") or "Cliente").strip()
    servicio = (data.get("servicio") or "Depilación").strip()

    if any(p in mensaje for p in ["reservar", "turno", "agendar", "confirmar"]) and hora:
        libres = horarios_libres(fecha)
        if hora not in libres:
            return jsonify({
                "ok": False,
                "respuesta": f"El horario {hora} del {fecha} no está disponible. Libres: {', '.join(libres) or 'ninguno'}."
            }), 409

        TURNOS_RESERVADOS.setdefault(fecha, []).append({
            "hora": hora,
            "cliente": cliente,
            "servicio": servicio,
        })
        return jsonify({
            "ok": True,
            "respuesta": f"Turno confirmado para {cliente} ({servicio}) el {fecha} a las {hora}."
        })

    libres = horarios_libres(fecha)
    return jsonify({
        "ok": True,
        "fecha": fecha,
        "horarios_disponibles": libres,
        "respuesta": f"Para el {fecha} tenemos disponibles: {', '.join(libres)}."
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
