"""
Django settings for config project.

Configuración pensada para desarrollo local y para despliegue sencillo.
Los valores sensibles se leen desde variables de entorno (archivo .env).
"""

import mimetypes
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from django.utils.csp import CSP

# Algunos sistemas (por ejemplo Windows) no reconocen las tipografías woff2.
mimetypes.add_type("font/woff2", ".woff2")
mimetypes.add_type("font/woff", ".woff")

BASE_DIR = Path(__file__).resolve().parent.parent

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - python-dotenv está en requirements.txt
    pass
else:
    load_dotenv(BASE_DIR / ".env")


def env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name, default=""):
    return [
        item.strip()
        for item in os.getenv(name, default).split(",")
        if item.strip()
    ]


# ---------------------------------------------------------------------------
# Seguridad y entorno
# ---------------------------------------------------------------------------

# En producción define DJANGO_SECRET_KEY con un valor largo y aleatorio.
DEFAULT_INSECURE_SECRET_KEY = (
    "django-insecure-dev-only-change-me-before-deploying"
)
SECRET_KEY = (
    os.getenv("DJANGO_SECRET_KEY", "").strip()
    or DEFAULT_INSECURE_SECRET_KEY
)

DEBUG = env_bool("DJANGO_DEBUG", True)

if not DEBUG and SECRET_KEY == DEFAULT_INSECURE_SECRET_KEY:
    raise ImproperlyConfigured(
        "Define DJANGO_SECRET_KEY con una clave segura antes de publicar "
        "el sitio con DJANGO_DEBUG=False."
    )

if DEBUG and env_bool("DJANGO_SECURE_SSL", False):
    raise ImproperlyConfigured(
        "No actives DJANGO_SECURE_SSL=True con DJANGO_DEBUG=True."
    )

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

# Render publica el hostname asignado al servicio en esta variable. Así el
# despliegue funciona sin tener que copiar la URL a mano.
RENDER_EXTERNAL_HOSTNAME = os.getenv(
    "RENDER_EXTERNAL_HOSTNAME", ""
).strip()

if (
    RENDER_EXTERNAL_HOSTNAME
    and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS
):
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

if not DEBUG and "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "No uses '*' en DJANGO_ALLOWED_HOSTS cuando el sitio está en "
        "producción. Indica el dominio real."
    )

CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")

# Si no se especifican orígenes CSRF, se derivan de los hosts públicos
# permitidos. Esto evita que el formulario falle al desplegar en Render.
if not CSRF_TRUSTED_ORIGINS and not DEBUG:
    CSRF_TRUSTED_ORIGINS = [
        f"https://{host}"
        for host in ALLOWED_HOSTS
        if host not in {"localhost", "127.0.0.1", "[::1]", "testserver"}
        and not host.startswith(".")
    ]

# Ruta del panel de administración. Cambiarla reduce los escaneos automatizados.
ADMIN_URL = (
    os.getenv("DJANGO_ADMIN_URL", "admin/").strip().strip("/") or "admin"
)
ADMIN_URL = f"{ADMIN_URL}/"

# Actívalo solo si el sitio está detrás de un proxy de confianza que sobrescribe
# X-Forwarded-For. Si se activa sin proxy, se puede falsificar la IP.
TRUST_X_FORWARDED_FOR = env_bool(
    "DJANGO_TRUST_X_FORWARDED_FOR", False
)

if env_bool("DJANGO_SECURE_SSL", False):
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.getenv("DJANGO_HSTS_SECONDS", "31536000"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = env_bool("DJANGO_HSTS_PRELOAD", False)
    # Útil detrás de un proxy o balanceador que termina TLS.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")


# ---------------------------------------------------------------------------
# Cabeceras y políticas de seguridad
# ---------------------------------------------------------------------------

# La cookie CSRF no necesita ser leída por JavaScript: el token viaja en el
# formulario mediante {% csrf_token %}.
CSRF_COOKIE_HTTPONLY = True

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

# Límites para peticiones del formulario. Los archivos subidos al admin no
# cuentan para DATA_UPLOAD_MAX_MEMORY_SIZE.
DATA_UPLOAD_MAX_MEMORY_SIZE = 256 * 1024
DATA_UPLOAD_MAX_NUMBER_FIELDS = 100

# Content Security Policy. Los scripts solo pueden venir del propio dominio
# (Bootstrap se sirve localmente) o llevar el nonce de la petición.
SECURE_CSP = {
    "default-src": [CSP.SELF],
    "base-uri": [CSP.SELF],
    "object-src": [CSP.NONE],
    "frame-ancestors": [CSP.NONE],
    "frame-src": [CSP.NONE],
    "form-action": [CSP.SELF],
    "img-src": [CSP.SELF, "data:"],
    "font-src": [CSP.SELF],
    "style-src": [CSP.SELF],
    "script-src": [CSP.SELF, CSP.NONCE],
    "connect-src": [CSP.SELF],
    "manifest-src": [CSP.SELF],
    "worker-src": [CSP.SELF],
}

if env_bool("DJANGO_SECURE_SSL", False):
    SECURE_CSP["upgrade-insecure-requests"] = True

# Límites de frecuencia (máximo de solicitudes, ventana en segundos).
CONTACT_RATE_LIMITS = (
    (int(os.getenv("CONTACT_RATE_LIMIT_10MIN", "5")), 10 * 60),
    (int(os.getenv("CONTACT_RATE_LIMIT_DAY", "20")), 24 * 60 * 60),
)
ADMIN_LOGIN_RATE_LIMITS = (
    (int(os.getenv("ADMIN_LOGIN_RATE_LIMIT_10MIN", "10")), 10 * 60),
)


# ---------------------------------------------------------------------------
# Aplicaciones
# ---------------------------------------------------------------------------

INSTALLED_APPS = [
    "django_mongodb_backend",
    "config.apps.MongoAdminConfig",
    "config.apps.MongoAuthConfig",
    "config.apps.MongoContentTypesConfig",
    "config.apps.MongoSessionsConfig",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "portfolio",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
    "portfolio.middleware.SecurityHeadersMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "portfolio.middleware.AdminLoginRateLimitMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

if not DEBUG:
    # En producción WhiteNoise sirve los estáticos recolectados.
    MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.csp",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# ---------------------------------------------------------------------------
# Base de datos
# ---------------------------------------------------------------------------

# MongoDB local por defecto. En producción define MONGODB_URI con la cadena de
# conexión del servidor (por ejemplo, un clúster de MongoDB Atlas).
DATABASES = {
    "default": {
        "ENGINE": "django_mongodb_backend",
        "HOST": os.getenv("MONGODB_URI", "mongodb://localhost:27017"),
        "NAME": os.getenv("MONGODB_NAME", "daniel_portfolio"),
        "OPTIONS": {
            "serverSelectionTimeoutMS": int(
                os.getenv("MONGODB_TIMEOUT_MS", "5000")
            ),
        },
    }
}

# Los apps de Django con modelos (admin, auth y contenttypes) necesitan
# migraciones propias para MongoDB basadas en ObjectIdAutoField.
MIGRATION_MODULES = {
    "admin": "mongo_migrations.admin",
    "auth": "mongo_migrations.auth",
    "contenttypes": "mongo_migrations.contenttypes",
    "sessions": "mongo_migrations.sessions",
}

DATABASE_ROUTERS = ["django_mongodb_backend.routers.MongoRouter"]


# ---------------------------------------------------------------------------
# Validación de contraseñas
# ---------------------------------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# ---------------------------------------------------------------------------
# Internacionalización
# ---------------------------------------------------------------------------

LANGUAGE_CODE = "es"
TIME_ZONE = "America/Guatemala"
USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------------------------
# Archivos estáticos
# ---------------------------------------------------------------------------

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

if not DEBUG:
    # Hashea y comprime los archivos estáticos en producción.
    STORAGES["staticfiles"] = {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    }


# ---------------------------------------------------------------------------
# Correo y formulario de contacto
# ---------------------------------------------------------------------------

DEFAULT_AUTO_FIELD = "django_mongodb_backend.fields.ObjectIdAutoField"

# Dirección que recibe las notificaciones del formulario. Si queda vacía, los
# mensajes solo se guardan en el admin del portafolio.
CONTACT_EMAIL = os.getenv("CONTACT_EMAIL", "")

DEFAULT_FROM_EMAIL = os.getenv(
    "DEFAULT_FROM_EMAIL",
    "Portafolio Daniel Álvarez <no-responder@localhost>",
)

_email_backend = os.getenv(
    "EMAIL_BACKEND",
    (
        "django.core.mail.backends.console.EmailBackend"
        if DEBUG
        else "django.core.mail.backends.smtp.EmailBackend"
    ),
)

_email_options = {}
if _email_backend == "django.core.mail.backends.smtp.EmailBackend":
    _email_options = {
        "host": os.getenv("EMAIL_HOST", "localhost"),
        "port": int(os.getenv("EMAIL_PORT", "587")),
        "username": os.getenv("EMAIL_HOST_USER", ""),
        "password": os.getenv("EMAIL_HOST_PASSWORD", ""),
        "use_tls": env_bool("EMAIL_USE_TLS", True),
        "use_ssl": env_bool("EMAIL_USE_SSL", False),
    }

MAILERS = {
    "default": {
        "BACKEND": _email_backend,
        "OPTIONS": _email_options,
    },
}
