import os
import sqlite3
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

HORARIOS_BASE = ["09:00", "10:00", "11:00", "12:00", "14:00", "15:00", "16:00", "17:00"]

# Configuración de la base de datos
DB_PATH = os.environ.get("DB_PATH", "turnos.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS turnos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            cliente TEXT NOT NULL,
            email TEXT,
            servicio TEXT NOT NULL,
            UNIQUE(fecha, hora)
        )
    ''')
    conn.commit()
    conn.close()

# Inicializamos la base de datos al arrancar
init_db()

def horarios_libres(fecha: str) -> list[str]:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT hora FROM turnos WHERE fecha = ?", (fecha,))
    ocupados = {row["hora"] for row in cursor.fetchall()}
    conn.close()
    return [h for h in HORARIOS_BASE if h not in ocupados]

def enviar_email(destinatario, cliente, fecha, hora, servicio):
    if not destinatario:
        return
    
    remitente = os.environ.get("EMAIL_USER")
    password = os.environ.get("EMAIL_PASS")
    
    if not remitente or not password:
        print("⚠️ Faltan las variables de entorno EMAIL_USER o EMAIL_PASS. No se envió el correo.")
        return

    msg = MIMEMultipart()
    msg['From'] = remitente
    msg['To'] = destinatario
    msg['Subject'] = "Confirmación de Turno - DDSur"
    
    cuerpo = f"""
    Hola {cliente},
    
    Tu turno para {servicio} ha sido confirmado.
    
    📅 Fecha: {fecha}
    ⏰ Hora: {hora}
    
    ¡Te esperamos!
    Saludos,
    El equipo de DDSur.
    """
    msg.attach(MIMEText(cuerpo, 'plain'))

    try:
        # Usar SSL directo en el puerto 465
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=15) as server:
            server.login(remitente, password)
            text = msg.as_string()
            server.sendmail(remitente, destinatario, text)
        print(f"✅ Email enviado a {destinatario}")
    except Exception as e:
        print(f"❌ Error al enviar email: {e}")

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
    email = (data.get("email") or "").strip()
    servicio = (data.get("servicio") or "Depilación").strip()

    if any(p in mensaje for p in ["reservar", "turno", "agendar", "confirmar"]) and hora:
        libres = horarios_libres(fecha)
        if hora not in libres:
            return jsonify({
                "ok": False,
                "respuesta": f"El horario {hora} del {fecha} no está disponible. Libres: {', '.join(libres) or 'ninguno'}."
            }), 409

        # Guardar en SQLite
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO turnos (fecha, hora, cliente, email, servicio)
                VALUES (?, ?, ?, ?, ?)
            ''', (fecha, hora, cliente, email, servicio))
            conn.commit()
            conn.close()
            
            # Enviar email si puso uno
            if email:
                print(f"DEBUG: Intentando enviar email a {email}")
                enviar_email(email, cliente, fecha, hora, servicio)  # <-- ESTA LÍNEA FALTABA
                mensaje_extra = " ¡Te enviamos un email con los detalles!"
            else:
                mensaje_extra = ""
            
            return jsonify({
                "ok": True,
                "respuesta": f"Turno confirmado para {cliente} ({servicio}) el {fecha} a las {hora}.{mensaje_extra}"
            })
        except sqlite3.IntegrityError:
            return jsonify({
                "ok": False,
                "respuesta": f"Uy, alguien acaba de reservar ese turno. Probá con otro."
            }), 409

    libres = horarios_libres(fecha)
    return jsonify({
        "ok": True,
        "fecha": fecha,
        "horarios_disponibles": libres,
        "respuesta": f"Para el {fecha} tenemos disponibles: {', '.join(libres)}."
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)