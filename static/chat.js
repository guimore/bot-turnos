const log = document.getElementById('log');
document.getElementById('fecha').value = new Date().toISOString().slice(0, 10);

function agregar(quien, texto) {
  const p = document.createElement('p');
  const b = document.createElement('b');
  b.textContent = quien + ': ';
  p.append(b, texto); // textContent: no interpreta HTML (evita XSS)
  log.appendChild(p);
  log.scrollTop = log.scrollHeight;
}

document.getElementById('enviar').addEventListener('click', async () => {
  const payload = {
    mensaje: document.getElementById('msg').value,
    fecha: document.getElementById('fecha').value,
    hora: document.getElementById('hora').value,
    cliente: document.getElementById('cliente').value,
    email: document.getElementById('email').value, // <-- NUEVO
  };
  agregar('Vos', `${payload.mensaje} (${payload.fecha} ${payload.hora})`);
  try {
    const r = await fetch('/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload),
    });
    const data = await r.json();
    agregar('Bot', data.respuesta);
  } catch (e) {
    agregar('Bot', 'No pude conectarme con el servidor.');
  }
});
