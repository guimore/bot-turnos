
# 🤖 Bot de Turnos

Aplicación web desarrollada en Python para la gestión y consulta de turnos.

## 🚀 Características

- Gestión de turnos
- Interfaz web amigable
- Backend desarrollado en Python
- Preparado para ejecutarse con Docker
- Control de versiones con Git y GitHub

## 📂 Estructura del proyecto

```text
bot-turnos/
│
├── app.py
├── requirements.txt
├── Dockerfile
├── .gitignore
└── README.md
```

## 🛠️ Tecnologías utilizadas

- Python
- Flask
- Docker
- Git
- GitHub

## ⚙️ Instalación

Clonar el repositorio:

```bash
git clone https://github.com/tu-usuario/bot-turnos.git
cd bot-turnos
```

Crear entorno virtual:

```bash
python -m venv venv
```

Activar entorno virtual:

### Windows

```bash
venv\Scripts\activate
```

### Linux

```bash
source venv/bin/activate
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```

## ▶️ Ejecución

```bash
python app.py
```

La aplicación estará disponible en:

```
http://localhost:5000
```

## 🐳 Ejecutar con Docker

Construir imagen:

```bash
docker build -t bot-turnos .
```

Ejecutar contenedor:

```bash
docker run -p 5000:5000 bot-turnos
```

## 📈 Próximas mejoras

- [ ] Interfaz Bootstrap
- [ ] Base de datos
- [ ] Gestión de usuarios
- [ ] API REST
- [ ] Notificaciones

## 👨‍💻 Autor

**Guido Mora**

SysAdmin | DevOps | Cloud & Automation

GitHub: https://github.com/guimore/bot-turnos
LinkedIn: https://linkedin.com/in/guido-j-mora
