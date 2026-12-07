from django.db import models


class ProfilePhoto(models.Model):
    """Foto de perfil almacenada como base64 en MongoDB.

    Se guarda en un único documento (``site_key="default"``). La vista
    ``profile_photo`` la decodifica y la sirve como imagen, de modo que el
    HTML no tiene que cargar el base64 en cada visita.
    """

    site_key = models.CharField(
        "clave", max_length=40, unique=True, default="default"
    )
    image_base64 = models.TextField("imagen (base64)")
    content_type = models.CharField(
        "tipo de contenido", max_length=50, default="image/jpeg"
    )
    byte_size = models.PositiveIntegerField("tamaño en bytes", default=0)
    alt_text = models.CharField(
        "texto alternativo",
        max_length=200,
        default="Daniel Álvarez",
    )
    updated_at = models.DateTimeField("actualizada", auto_now=True)

    class Meta:
        verbose_name = "foto de perfil"
        verbose_name_plural = "foto de perfil"

    def __str__(self):
        return self.alt_text or "Foto de perfil"


class RequestThrottle(models.Model):
    """Registro de solicitudes usado para limitar spam y fuerza bruta.

    Cada documento representa una solicitud aceptada. Los registros antiguos
    se eliminan de forma ocasional desde ``portfolio.ratelimit``.
    """

    key = models.CharField("clave", max_length=200)
    created_at = models.DateTimeField("creada", auto_now_add=True)

    class Meta:
        verbose_name = "control de solicitudes"
        verbose_name_plural = "control de solicitudes"
        indexes = [
            models.Index(
                fields=["key", "-created_at"],
                name="throttle_key_idx",
            ),
            models.Index(
                fields=["-created_at"],
                name="throttle_created_idx",
            ),
        ]

    def __str__(self):
        return f"{self.key} · {self.created_at:%Y-%m-%d %H:%M:%S}"


class ContactMessage(models.Model):
    """Mensaje enviado desde el formulario de contacto del portafolio."""

    name = models.CharField("nombre", max_length=120)
    email = models.EmailField("correo electrónico")
    subject = models.CharField("asunto", max_length=160, blank=True)
    message = models.TextField("mensaje", max_length=3000)
    created_at = models.DateTimeField("recibido", auto_now_add=True)
    is_read = models.BooleanField("leído", default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "mensaje de contacto"
        verbose_name_plural = "mensajes de contacto"
        indexes = [
            models.Index(fields=["-created_at"], name="contact_created_idx"),
            models.Index(fields=["is_read"], name="contact_is_read_idx"),
        ]

    def __str__(self):
        return f"{self.name} <{self.email}>"
