import base64
import binascii
import hashlib
import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.http import (
    HttpResponse,
    HttpResponseNotModified,
    HttpResponseNotFound,
)
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_safe

from .forms import ContactForm
from .images import ALLOWED_IMAGE_TYPES
from .models import ProfilePhoto
from .ratelimit import client_ip, is_rate_limited

logger = logging.getLogger(__name__)

SUCCESS_MESSAGE = (
    "¡Gracias! Tu mensaje se envió correctamente. "
    "Te responderé lo antes posible."
)

PLACEHOLDER_PHOTO = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" role="img" aria-label="Foto de perfil no disponible">
<rect width="400" height="400" fill="#1a211d"/>
<circle cx="200" cy="152" r="68" fill="#b5f3c9" fill-opacity="0.18"/>
<path d="M84 344c18-62 62-96 116-96s98 34 116 96" fill="#b5f3c9" fill-opacity="0.18"/>
<text x="200" y="238" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="54" font-weight="600" fill="#b5f3c9">DA</text>
</svg>"""


def _home_context(form=None):
    photo = (
        ProfilePhoto.objects.order_by("-updated_at")
        .only("updated_at", "alt_text")
        .first()
    )
    return {
        "form": form or ContactForm(),
        "year": timezone.localdate().year,
        "contact_email": settings.CONTACT_EMAIL,
        "profile_photo_version": (
            int(photo.updated_at.timestamp())
            if photo and photo.updated_at
            else 0
        ),
        "profile_photo_alt": (
            f"Retrato de {photo.alt_text}"
            if photo and photo.alt_text
            else "Retrato de Daniel Álvarez"
        ),
    }


def _send_notification(contact_message):
    """Notifica por correo al dueño del portafolio.

    El mensaje siempre queda guardado en la base de datos. Si el envío de
    correo falla o no hay un destinatario configurado, el usuario no ve un
    error: solo se registra en el log del servidor.
    """

    recipient = getattr(settings, "CONTACT_EMAIL", "").strip()
    if not recipient:
        logger.info(
            "Mensaje de contacto guardado. CONTACT_EMAIL no está configurado."
        )
        return

    subject = f"Nuevo mensaje de {contact_message.name}"
    if contact_message.subject:
        subject = f"{subject}: {contact_message.subject}"

    body = (
        "Has recibido un nuevo mensaje desde el portafolio.\n\n"
        f"Nombre: {contact_message.name}\n"
        f"Correo: {contact_message.email}\n"
        f"Asunto: {contact_message.subject or '(sin asunto)'}\n\n"
        f"{contact_message.message}\n\n"
        "Enviado el "
        f"{timezone.localtime(contact_message.created_at):%d/%m/%Y a las %H:%M}"
    )

    try:
        send_mail(
            subject,
            body,
            settings.DEFAULT_FROM_EMAIL,
            [recipient],
            using="default",
        )
    except Exception:
        logger.exception("No se pudo enviar la notificación del formulario.")


def home(request):
    return render(request, "portfolio/index.html", _home_context())


def robots_txt(request):
    """Evita que los buscadores indexen el panel de administración."""

    admin_path = f"/{settings.ADMIN_URL.strip('/')}/"
    lines = [
        "User-agent: *",
        "Allow: /",
        f"Disallow: {admin_path}",
        "",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


@require_safe
def profile_photo(request):
    """Sirve la foto de perfil guardada como base64 en MongoDB."""

    photo = ProfilePhoto.objects.order_by("-updated_at").first()

    if not photo:
        return HttpResponse(
            PLACEHOLDER_PHOTO,
            content_type="image/svg+xml",
            headers={"Cache-Control": "no-store"},
        )

    if photo.content_type not in ALLOWED_IMAGE_TYPES:
        return HttpResponseNotFound()

    try:
        raw = photo.image_base64.encode("ascii")
        data = base64.b64decode(raw, validate=True)
    except (UnicodeEncodeError, binascii.Error, ValueError):
        return HttpResponseNotFound()

    if not data:
        return HttpResponseNotFound()

    etag = f'"{hashlib.sha256(data).hexdigest()}"'

    if request.headers.get("If-None-Match") == etag:
        response = HttpResponseNotModified()
    else:
        response = HttpResponse(data, content_type=photo.content_type)

    extension = {
        "image/jpeg": "jpg",
        "image/png": "png",
        "image/webp": "webp",
        "image/gif": "gif",
    }[photo.content_type]

    response["Cache-Control"] = "public, max-age=86400"
    response["ETag"] = etag
    response["Content-Disposition"] = (
        f'inline; filename="daniel-alvarez.{extension}"'
    )
    return response


@require_http_methods(["POST"])
def contact(request):
    # Límite por IP para frenar spam y ataques de fuerza bruta.
    if is_rate_limited(
        f"contact:{client_ip(request)}",
        settings.CONTACT_RATE_LIMITS,
    ):
        return render(request, "429.html", status=429)

    # Honeypot: si viene relleno, simulamos éxito y no guardamos nada.
    if request.POST.get("website", "").strip():
        messages.success(request, SUCCESS_MESSAGE)
        return redirect(f"{reverse('home')}#contacto")

    form = ContactForm(request.POST)

    if form.is_valid():
        contact_message = form.save()
        _send_notification(contact_message)
        messages.success(request, SUCCESS_MESSAGE)
        return redirect(f"{reverse('home')}#contacto")

    messages.error(
        request,
        "Revisa los campos marcados e inténtalo de nuevo.",
    )
    return render(request, "portfolio/index.html", _home_context(form))
