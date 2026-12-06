from django.db import models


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

    def __str__(self):
        return f"{self.name} <{self.email}>"
