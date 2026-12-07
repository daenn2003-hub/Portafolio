# Portafolio de Daniel Álvarez

Portafolio personal desarrollado con **Django 6** y **MongoDB**. Presenta el
perfil profesional, proyectos destacados, stack tecnológico y un formulario de
contacto funcional cuyos mensajes se guardan en MongoDB.

## Despliegue rápido

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/daenn2003-hub/Portafolio)

El repositorio incluye `render.yaml`, `build.sh` y `Procfile`. La guía completa
para crear MongoDB Atlas, desplegar, cargar la foto y poner el enlace en el CV
está en [DEPLOY.md](DEPLOY.md).

## Características

- Diseño responsive con Bootstrap 5 y estilos propios.
- Secciones de inicio, sobre mí, proyectos, stack tecnológico y contacto.
- Foto de perfil almacenada como **base64 en MongoDB** y servida desde
  `/foto-perfil/`.
- Modales con el detalle de cada proyecto.
- Formulario de contacto con validación en servidor, honeypot y **límite de
  solicitudes por IP**.
- Mensajes guardados en **MongoDB** y administrables desde el panel.
- Panel de administración de Django funcionando sobre MongoDB (usuarios,
  sesiones y permisos incluidos), con límite de intentos de login.
- Notificación por correo opcional al recibir un mensaje.
- Navegación activa, animaciones suaves y respeto por
  `prefers-reduced-motion`.
- **Content Security Policy (CSP)**, cabeceras de seguridad y cookies
  endurecidas.
- Bootstrap, tipografías y demás recursos servidos localmente (sin CDN).
- Archivos estáticos servidos en producción con WhiteNoise.
- Páginas 404, 429 y 500 personalizadas, y `robots.txt` para buscadores (el
  admin queda fuera de la indexación).

## Stack del proyecto

- **Django 6.1** — framework web.
- **django-mongodb-backend 6.1** — backend oficial de MongoDB para Django.
- **PyMongo 4** — driver de MongoDB (usado por el backend).
- **Bootstrap 5** — interfaz (servido localmente desde `static/vendor/`).
- **WhiteNoise** — archivos estáticos en producción.
- **Tipografías locales** — Inter y Space Grotesk en `static/fonts/`.

## Requisitos

- Python 3.12 o superior.
- pip.
- **MongoDB 7.0 o superior** en ejecución (local o MongoDB Atlas).
  - El proyecto usa MongoDB como única base de datos; no requiere SQLite.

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
```

Asegúrate de que MongoDB esté corriendo. Por ejemplo:

```bash
# Windows (si está instalado como servicio)
net start MongoDB

# macOS con Homebrew
brew services start mongodb-community

# Linux con systemd
sudo systemctl start mongod

# O manualmente
mongod --dbpath "ruta/a/tus/datos"
```

Por defecto el proyecto se conecta a `mongodb://localhost:27017` y usa la base
de datos `daniel_portfolio`. Puedes cambiarlo con `MONGODB_URI` y
`MONGODB_NAME` en el archivo `.env`.

```bash
# 4. Crear las colecciones e índices en MongoDB
python manage.py migrate

# 5. Crear un usuario para el admin
python manage.py createsuperuser

# 6. Ejecutar el servidor
python manage.py runserver
```

El sitio estará disponible en <http://127.0.0.1:8000> y el panel de
administración en <http://127.0.0.1:8000/admin> (o en la ruta que definas con
`DJANGO_ADMIN_URL`).

## Base de datos

La configuración vive en `config/settings.py`:

```python
DATABASES = {
    "default": {
        "ENGINE": "django_mongodb_backend",
        "HOST": os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
        "NAME": os.getenv("MONGODB_NAME", "daniel_portfolio"),
    }
}
```

Django crea automáticamente las colecciones que necesita:

- `portfolio_contactmessage` — mensajes del formulario.
- `auth_user`, `auth_group`, `auth_permission` — usuarios y permisos.
- `django_session` — sesiones.
- `django_admin_log` — historial del admin.
- `django_content_type` — tipos de contenido.

Puedes revisarlas con MongoDB Compass o `mongosh`:

```bash
mongosh "mongodb://localhost:27017/daniel_portfolio" --eval "db.getCollectionNames()"
```

### Migraciones de MongoDB

Como MongoDB no soporta `AutoField`/`BigAutoField`, los apps de Django que
tienen modelos usan `ObjectIdAutoField`. Por eso el proyecto incluye
migraciones propias en `mongo_migrations/` (admin, auth, contenttypes y
sessions), configuradas con `MIGRATION_MODULES`. Si actualizas Django, revisa
esas migraciones.

## Foto de perfil

La foto se guarda como base64 en la colección `portfolio_profilephoto` y se
sirve en `/foto-perfil/` con cabeceras de caché. Para cargarla o reemplazarla:

```bash
python manage.py set_profile_photo "ruta/a/tu-foto.jpg" --alt "Daniel Álvarez"
```

Formatos admitidos: JPEG, PNG, WebP y GIF (máximo 5 MB). También puedes
reemplazarla desde el panel de administración, en **Foto de perfil**, subiendo
el archivo. Si no existe ninguna foto, `/foto-perfil/` devuelve un marcador de
posición SVG.

## Seguridad

El proyecto incluye varias capas de protección pensadas para publicar el
portafolio:

- **CSRF** en todos los formularios y **escape automático** de las plantillas.
- **Honeypot** y **validación estricta** de los campos del formulario.
- **Límite de solicitudes por IP**: 5 mensajes cada 10 minutos y 20 al día por
  defecto (`CONTACT_RATE_LIMIT_10MIN` y `CONTACT_RATE_LIMIT_DAY`).
- **Límite de intentos de login** en el admin: 10 cada 10 minutos por defecto
  (`ADMIN_LOGIN_RATE_LIMIT_10MIN`).
- **Content Security Policy** con scripts limitados al propio dominio y nonces.
- **Cabeceras** `X-Frame-Options: DENY`, `Permissions-Policy`,
  `Cross-Origin-Resource-Policy`, `Referrer-Policy` y
  `X-Content-Type-Options: nosniff`.
- **Cookies** `HttpOnly` y `SameSite=Lax`; `Secure` cuando se activa HTTPS.
- **Sin SQLite** y sin consultas SQL concatenadas: todo pasa por el ORM y
  MongoDB.
- **Secret key obligatoria** en producción: el servidor no arranca con
  `DEBUG=False` si sigue usando la clave de desarrollo.
- **Admin con ruta configurable** mediante `DJANGO_ADMIN_URL`.
- **Imágenes validadas por firma binaria**, no por extensión.

Antes de publicar, revisa la sección de despliegue y ejecuta:

```bash
python manage.py check --deploy
```

## Configuración del contacto

El formulario siempre guarda los mensajes en MongoDB. Para recibir también una
notificación por correo:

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
validación del formulario, el honeypot, el envío de notificaciones, los límites
de frecuencia, la foto de perfil, las cabeceras de seguridad y el funcionamiento
del admin sobre MongoDB. Necesitan una instancia de MongoDB en ejecución:
Django crea y elimina automáticamente la base de pruebas
`test_daniel_portfolio`.

## Estructura del proyecto

```text
config/                 Configuración de Django
  apps.py               AppConfigs con ObjectIdAutoField para MongoDB
  settings.py           Configuración general y conexión a MongoDB
  urls.py               Rutas del proyecto
mongo_migrations/       Migraciones compatibles con MongoDB
  admin/
  auth/
  contenttypes/
  sessions/
portfolio/
  admin.py              Administración de mensajes y foto de perfil
  forms.py              Formulario de contacto
  images.py             Validación de imágenes por firma binaria
  middleware.py         Cabeceras y límite de login del admin
  models.py             ContactMessage, ProfilePhoto y RequestThrottle
  ratelimit.py          Límite de solicitudes basado en MongoDB
  tests.py              Pruebas
  urls.py               Rutas de la aplicación
  views.py              Vistas, formulario y foto de perfil
  management/commands/
    set_profile_photo.py  Carga la foto como base64 en MongoDB
static/
  css/style.css         Estilos del portafolio
  css/fonts.css         Tipografías locales
  css/error.css         Estilos de las páginas de error
  fonts/                Archivos woff2 y licencia
  js/main.js            Navegación, animaciones y formulario
  images/favicon.svg
  vendor/bootstrap/     Bootstrap servido localmente
  admin/css/            Estilos extra del admin (vista previa de la foto)
templates/portfolio/
  index.html            Página principal
templates/404.html      Página de error 404
templates/429.html      Página de límite de solicitudes
templates/500.html      Página de error 500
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
- **Foto de perfil:** cárgala o reemplázala con
  `python manage.py set_profile_photo "ruta/foto.jpg"` o desde el admin.
- **Currículum:** si agregas un PDF en `static/`, puedes enlazarlo desde el
  hero o la sección de contacto.

## Despliegue

### Render (recomendado)

El repositorio incluye `render.yaml`, `build.sh` y `Procfile`. Render ejecuta
`collectstatic` y `migrate` durante el build, arranca con Gunicorn y genera
`DJANGO_SECRET_KEY` automáticamente. El proyecto detecta
`RENDER_EXTERNAL_HOSTNAME` y deriva `CSRF_TRUSTED_ORIGINS`, así que solo
necesitas configurar `MONGODB_URI`. Guía paso a paso: [DEPLOY.md](DEPLOY.md).

### Otros hostings

Antes de publicar, en `.env` o en las variables de entorno del servidor:

```env
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=una-clave-larga-y-aleatoria
DJANGO_ALLOWED_HOSTS=tudominio.com,www.tudominio.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://tudominio.com,https://www.tudominio.com
DJANGO_SECURE_SSL=True
DJANGO_ADMIN_URL=panel-8f3a/
DJANGO_TRUST_X_FORWARDED_FOR=False

# Límites antiabuso (opcionales; estos son los valores por defecto).
CONTACT_RATE_LIMIT_10MIN=5
CONTACT_RATE_LIMIT_DAY=20
ADMIN_LOGIN_RATE_LIMIT_10MIN=10

# MongoDB Atlas o un servidor MongoDB accesible desde el hosting.
MONGODB_URI=mongodb+srv://usuario:contraseña@cluster.mongodb.net/?retryWrites=true&w=majority
MONGODB_NAME=daniel_portfolio
```

> Si cambias `DJANGO_ADMIN_URL`, el panel quedará en esa ruta y `robots.txt`
> la bloqueará automáticamente. No la compartas en el CV: es solo una capa
> extra de defensa, no un sustituto de una contraseña fuerte.

Después:

```bash
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py check --deploy
```

> Ejecuta `collectstatic` con `DJANGO_DEBUG=False`, igual que el resto de
> variables de producción, para que se genere el manifiesto de archivos con
> hash. Si lo ejecutas en modo desarrollo, el servidor de producción no
> encontrará los nombres hasheados.

> `check --deploy` puede advertir que `SECURE_HSTS_PRELOAD` está desactivado.
> Es opcional: actívalo solo si todos los subdominios del dominio usan HTTPS de
> forma permanente.

Con WhiteNoise, el propio Django sirve los archivos estáticos recolectados en
`staticfiles/`. En un servidor Linux puedes arrancar con:

```bash
gunicorn config.wsgi:application
```

> **Nota sobre MongoDB:** en plataformas con disco efímero (por ejemplo, algunos
> hostings gratuitos) una base local puede perderse en cada despliegue. Para
> conservar los mensajes usa un servicio gestionado como MongoDB Atlas y
> permite las conexiones desde la IP del servidor.

## Licencia

Contenido y diseño personales de Daniel Álvarez. El código puede servir como
referencia para otros portafolios.
