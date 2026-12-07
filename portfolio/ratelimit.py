"""Limitador de solicitudes basado en MongoDB.

Se usa para frenar el spam del formulario de contacto y los intentos de
fuerza bruta contra el login del admin. No sustituye a un WAF, pero evita
abusos básicos sin añadir dependencias externas.
"""

import datetime
import hashlib
import secrets

from django.conf import settings
from django.utils import timezone

from .models import RequestThrottle

# Cada cuántas comprobaciones se limpian los registros antiguos.
_CLEANUP_PROBABILITY = 50
_RETENTION = datetime.timedelta(days=2)


def client_ip(request) -> str:
    """Devuelve la IP del cliente.

    ``X-Forwarded-For`` solo se tiene en cuenta si el despliegue lo indica
    explícitamente (``DJANGO_TRUST_X_FORWARDED_FOR=True``). De lo contrario,
    cualquiera podría falsificar la cabecera y saltarse el límite.
    """

    if getattr(settings, "TRUST_X_FORWARDED_FOR", False):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return forwarded.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR", "") or "unknown"


def is_rate_limited(key: str, limits) -> bool:
    """Comprueba los límites y registra la solicitud si se permite.

    ``limits`` es una secuencia de pares ``(máximo, ventana_en_segundos)``.
    Devuelve ``True`` si se superó cualquiera de los límites.
    """

    now = timezone.now()

    # No se guarda la IP en claro: la clave se deriva con la SECRET_KEY.
    key_hash = hashlib.sha256(
        f"{settings.SECRET_KEY}:{key}".encode("utf-8")
    ).hexdigest()

    for max_events, window_seconds in limits:
        since = now - datetime.timedelta(seconds=window_seconds)
        recent = RequestThrottle.objects.filter(
            key=key_hash, created_at__gte=since
        ).count()
        if recent >= max_events:
            return True

    RequestThrottle.objects.create(key=key_hash)

    # Limpieza probabilística: evita que la colección crezca sin control sin
    # ejecutar un DELETE en cada solicitud.
    if secrets.randbelow(_CLEANUP_PROBABILITY) == 0:
        RequestThrottle.objects.filter(
            created_at__lt=now - _RETENTION
        ).delete()

    return False
