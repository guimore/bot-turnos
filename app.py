from datetime import datetime
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

HORARIOS_BASE = ["09:00", "10:00", "11:00", "12:00", "14:00", "15:00", "16:00", "17:00"]
TURNOS_RESERVADOS = {}


def horarios_libres(fecha: str) -> list[str]:
    ocupados = {t["hora"] for t in TURNOS_RESERVADOS.get(fecha, [])}
    return [h for h in HORARIOS_BASE if h not in ocupados]


@app.route("/", methods=["GET"])
def home():
    return render_template("chat.html")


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