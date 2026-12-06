# Portafolio de Daniel Álvarez

Portafolio personal desarrollado con **Django 6**. Presenta el perfil
profesional, proyectos destacados, stack tecnológico y un formulario de
contacto funcional.

## Características

- Diseño responsive con Bootstrap 5 y estilos propios.
- Secciones de inicio, sobre mí, proyectos, stack tecnológico y contacto.
- Modales con el detalle de cada proyecto.
- Formulario de contacto con validación en servidor y protección antispam
  (honeypot).
- Los mensajes se guardan en la base de datos y se pueden administrar desde
  `/admin`.
- Notificación por correo opcional al recibir un mensaje.
- Navegación activa, animaciones suaves y respeto por
  `prefers-reduced-motion`.
- Archivos estáticos servidos en producción con WhiteNoise.

## Requisitos

- Python 3.12 o superior.
- pip.

## Instalación local

```bash
# 1. Crear y activar el entorno virtual
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Crear el archivo de configuración local
copy .env.example .env      # Windows
cp .env.example .env        # macOS / Linux

# 4. Aplicar migraciones
python manage.py migrate

# 5. Crear un usuario para el admin
python manage.py createsuperuser

# 6. Ejecutar el servidor
python manage.py runserver
```

El sitio estará disponible en <http://127.0.0.1:8000> y el panel de
administración en <http://127.0.0.1:8000/admin>.

## Configuración del contacto

El formulario siempre guarda los mensajes en la base de datos. Para recibir
también una notificación por correo:

1. Copia `.env.example` a `.env`.
2. Define `CONTACT_EMAIL` con tu dirección.
3. Configura las variables SMTP (`EMAIL_BACKEND`, `EMAIL_HOST`,
   `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, etc.).

En desarrollo, el backend de consola imprime los correos en la terminal. Si
`CONTACT_EMAIL` queda vacío, no se intenta enviar correo y el mensaje solo se
guarda para revisarlo en `/admin`.

> Para Gmail necesitas una **contraseña de aplicación**, no tu contraseña
> normal.

## Pruebas

```bash
python manage.py test
```

Las pruebas cubren la carga de la página, el guardado de mensajes, la
validación del formulario, el honeypot y el envío de notificaciones.

## Estructura del proyecto

```text
config/                 Configuración de Django
portfolio/
  admin.py              Administración de mensajes de contacto
  forms.py              Formulario de contacto
  models.py             Modelo ContactMessage
  tests.py              Pruebas
  urls.py               Rutas de la aplicación
  views.py              Vista principal y procesamiento del formulario
static/
  css/style.css         Estilos del portafolio
  js/main.js            Navegación, animaciones y formulario
  images/favicon.svg
templates/portfolio/
  index.html            Página principal
requirements.txt
.env.example
manage.py
```

## Personalización

- **Textos, proyectos y stack:** edita
  `templates/portfolio/index.html`.
- **Colores y tipografías:** edita las variables al inicio de
  `static/css/style.css`.
- **Mensajes recibidos:** entran al modelo `ContactMessage` y se gestionan
  desde el admin.
- **Currículum:** si agregas un PDF en `static/`, puedes enlazarlo desde el
  hero o la sección de contacto.

## Despliegue

Antes de publicar, en `.env` o en las variables de entorno del servidor:

```env
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=una-clave-larga-y-aleatoria
DJANGO_ALLOWED_HOSTS=tudominio.com,www.tudominio.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://tudominio.com,https://www.tudominio.com
DJANGO_SECURE_SSL=True
```

Después:

```bash
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py check --deploy
```

Con WhiteNoise, el propio Django sirve los archivos estáticos recolectados en
`staticfiles/`. En un servidor Linux puedes arrancar con:

```bash
gunicorn config.wsgi:application
```

> **Nota sobre SQLite:** funciona bien para un portafolio pequeño, pero en
> plataformas con disco efímero la base de datos puede reiniciarse en cada
> despliegue. Si necesitas conservar los mensajes, usa PostgreSQL o un disco
> persistente.

## Licencia

Contenido y diseño personales de Daniel Álvarez. El código puede servir como
referencia para otros portafolios.
