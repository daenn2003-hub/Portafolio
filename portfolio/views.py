import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .forms import ContactForm

logger = logging.getLogger(__name__)

SUCCESS_MESSAGE = (
    "¡Gracias! Tu mensaje se envió correctamente. "
    "Te responderé lo antes posible."
)


def _home_context(form=None):
    return {
        "form": form or ContactForm(),
        "year": timezone.localdate().year,
        "contact_email": settings.CONTACT_EMAIL,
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


@require_http_methods(["POST"])
def contact(request):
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
