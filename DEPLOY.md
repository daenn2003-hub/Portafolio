# Despliegue en Render + MongoDB Atlas

Esta guía deja el portafolio publicado con HTTPS y una URL que puedes poner en
tu CV. El repositorio ya incluye `render.yaml`, `build.sh` y `Procfile`.

## Lo que ya está preparado

- `render.yaml` configura el servicio web, el build y las variables seguras.
- `build.sh` instala dependencias, recolecta estáticos y aplica migraciones.
- `config/settings.py` detecta automáticamente `RENDER_EXTERNAL_HOSTNAME` y
  deriva `CSRF_TRUSTED_ORIGINS`, así no tienes que copiar la URL a mano.
- WhiteNoise sirve los archivos estáticos en producción.
- El proyecto fuerza `DEBUG=False`, HTTPS, cookies seguras y una clave secreta
  generada por Render.

## Lo único que debes hacer tú

Crear las cuentas de **MongoDB Atlas** y **Render**. Esos servicios piden tu
correo y aceptar sus términos, así que no puedo crearlos por ti. El resto ya
está en el repositorio.

## 1. Crear MongoDB Atlas

1. Entra a <https://www.mongodb.com/atlas> y crea una cuenta.
2. Crea un clúster gratuito **M0**.
3. En **Database Access**, crea un usuario con contraseña fuerte y permisos
   `Read and write to any database` (o solo sobre `daniel_portfolio`).
4. En **Network Access**, agrega la IP `0.0.0.0/0`. Es lo más simple para
   Render. Usa una contraseña fuerte y no reutilices la del correo.
5. En **Connect → Drivers**, copia la cadena de conexión. Se ve así:

```text
mongodb+srv://usuario:contraseña@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
```

Si la contraseña tiene caracteres especiales (`@`, `:`, `/`, `#`, etc.),
codifícala para URL o usa una contraseña alfanumérica.

## 2. Desplegar en Render

### Opción rápida: botón de Render

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/daenn2003-hub/Portafolio)

1. Inicia sesión en Render con GitHub.
2. Pulsa el botón y autoriza el repositorio.
3. Render leerá `render.yaml` y te pedirá **MONGODB_URI**. Pega la cadena de
   Atlas del paso anterior.
4. Pulsa **Apply** / **Deploy**.
5. Espera a que el servicio quede en estado **Live**.

### Opción manual

Si prefieres hacerlo sin el botón:

1. Render → **New → Web Service**.
2. Conecta el repositorio `Portafolio`.
3. Configura:

```text
Runtime: Python
Build Command: bash build.sh
Start Command: gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

4. Agrega las variables que aparecen en `render.yaml`. La única obligatoria
   que debes pegar a mano es `MONGODB_URI`. Render genera
   `DJANGO_SECRET_KEY` automáticamente.
5. Despliega.

## 3. Crear tu usuario de administración

Cuando el servicio esté **Live**, abre una **Shell** en Render y ejecuta:

```bash
python manage.py createsuperuser
```

Si Render no te muestra la Shell, puedes crearlo desde tu computadora
apuntando a Atlas:

```powershell
$env:MONGODB_URI="mongodb+srv://usuario:contraseña@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority"
.\venv\Scripts\python.exe manage.py createsuperuser
```

El admin de producción queda en:

```text
https://TU-SERVICIO.onrender.com/panel-7f3a9c/
```

Puedes cambiar `panel-7f3a9c/` en `render.yaml` o en las variables de Render
antes de desplegar. No uses `/admin/` en producción.

## 4. Subir la foto a producción

La foto no está en GitHub: está guardada como base64 en MongoDB. Tienes que
cargarla en Atlas una vez.

**Opción A: desde el admin**

1. Entra a `https://TU-SERVICIO.onrender.com/panel-7f3a9c/`.
2. Ve a **Foto de perfil**.
3. Sube `1792023695926.jpg`.
4. Guarda.

**Opción B: desde tu computadora**

```powershell
$env:MONGODB_URI="mongodb+srv://usuario:contraseña@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority"
.\venv\Scripts\python.exe manage.py set_profile_photo "C:\Users\da685\OneDrive\Imágenes\1792023695926.jpg"
```

## 5. Probar antes de ponerlo en el CV

Abre la URL en una ventana de incógnito y en el celular:

- Candado HTTPS visible.
- Foto en “Sobre mí”.
- Proyectos y modales funcionando.
- Formulario de contacto guardando el mensaje.
- Si configuraste correo, que llegue la notificación.

Revisa también el admin para confirmar que el mensaje de prueba aparece.

## 6. Correo del formulario

Si quieres recibir los mensajes por correo, agrega en Render:

```env
CONTACT_EMAIL=tucorreo@ejemplo.com
DEFAULT_FROM_EMAIL=Portafolio Daniel Álvarez <no-responder@tudominio.com>
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=tucorreo@gmail.com
EMAIL_HOST_PASSWORD=contraseña-de-aplicación
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
```

Para Gmail necesitas una **contraseña de aplicación**, no tu contraseña
normal. Si tu hosting bloquea SMTP, usa las credenciales SMTP de SendGrid,
Mailgun o Resend.

Si dejas `CONTACT_EMAIL` vacío, los mensajes igual se guardan en MongoDB y los
puedes leer desde el admin.

## 7. Poner el enlace en el CV

Usa la URL pública, por ejemplo:

```text
https://daniel-portfolio.onrender.com
```

- **Word:** selecciona el texto → Insertar → Vínculo.
- **PDF:** verifica que el enlace sea clickeable.
- **LinkedIn:** Contact info → Website.
- **CV impreso:** agrega un código QR con la misma URL.

## 8. Dominio propio (opcional)

Para algo como `https://danielalvarez.dev`:

1. Compra el dominio.
2. Render → Settings → **Custom Domains** → agrega el dominio.
3. Crea los registros DNS que Render indique.
4. Agrega en Render:

```env
DJANGO_ALLOWED_HOSTS=danielalvarez.dev,www.danielalvarez.dev
DJANGO_CSRF_TRUSTED_ORIGINS=https://danielalvarez.dev,https://www.danielalvarez.dev
```

Render emite el certificado HTTPS automáticamente.

## Problemas comunes

- **400 Bad Request:** falta el dominio en `DJANGO_ALLOWED_HOSTS`.
- **CSRF verification failed:** falta el origen en
  `DJANGO_CSRF_TRUSTED_ORIGINS`.
- **El sitio carga sin estilos:** el build no ejecutó `collectstatic`.
- **No aparece la foto:** no se cargó en el MongoDB de producción.
- **El formulario no envía correo:** revisa `CONTACT_EMAIL` y las variables
  SMTP; el mensaje igual queda guardado en Mongo.
- **La primera visita tarda:** el plan gratuito de Render duerme el servicio.
  Para un CV, considera el plan pago o un monitor de uptime.

## Nota de seguridad

El plan gratuito de Render duerme el servicio tras un tiempo sin visitas. Para
un CV posiblemente quieras un plan pago, o un monitor que haga una petición
cada 5–10 minutos. No compartas la ruta del admin ni el archivo `.env`.
