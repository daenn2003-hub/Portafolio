import re

from django import forms

from .models import ContactMessage

# Caracteres de control que nunca deben llegar a los campos de una sola línea.
_SINGLE_LINE_CONTROL = re.compile(r"[\x00-\x1f\x7f]")
# En mensajes se permiten saltos de línea y tabulaciones, pero no otros
# caracteres de control invisibles.
_MULTILINE_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _clean_single_line(value: str) -> str:
    return _SINGLE_LINE_CONTROL.sub("", value).strip()


class ContactForm(forms.ModelForm):
    """Formulario público de contacto.

    Incluye un campo trampa (honeypot) invisible para las personas y que los
    bots suelen rellenar. La vista descarta esos envíos de forma silenciosa.
    """

    website = forms.CharField(
        required=False,
        max_length=200,
        label="Sitio web",
        widget=forms.TextInput(
            attrs={
                "class": "hp-field",
                "tabindex": "-1",
                "autocomplete": "off",
            }
        ),
    )

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        labels = {
            "name": "Nombre",
            "email": "Correo electrónico",
            "subject": "Asunto",
            "message": "Mensaje",
        }
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Tu nombre",
                    "autocomplete": "name",
                    "maxlength": 120,
                    "aria-describedby": "error-id_name",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "tu@correo.com",
                    "autocomplete": "email",
                    "inputmode": "email",
                    "aria-describedby": "error-id_email",
                }
            ),
            "subject": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "¿Sobre qué quieres hablar? (opcional)",
                    "autocomplete": "off",
                    "maxlength": 160,
                    "aria-describedby": "error-id_subject",
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "placeholder": "Cuéntame brevemente tu idea o propuesta...",
                    "rows": 5,
                    "maxlength": 3000,
                    "aria-describedby": "error-id_message",
                }
            ),
        }
        error_messages = {
            "name": {"required": "Escribe tu nombre."},
            "email": {"required": "Escribe tu correo electrónico."},
            "message": {"required": "Escribe un mensaje."},
        }

    def clean_name(self):
        name = _clean_single_line(self.cleaned_data["name"])
        if len(name) < 2:
            raise forms.ValidationError("El nombre es demasiado corto.")
        if "<" in name or ">" in name:
            raise forms.ValidationError(
                "El nombre contiene caracteres no permitidos."
            )
        return name

    def clean_email(self):
        return _clean_single_line(self.cleaned_data["email"]).lower()

    def clean_subject(self):
        subject = _clean_single_line(self.cleaned_data.get("subject", ""))
        if "<" in subject or ">" in subject:
            raise forms.ValidationError(
                "El asunto contiene caracteres no permitidos."
            )
        return subject

    def clean_message(self):
        message = _MULTILINE_CONTROL.sub(
            "", self.cleaned_data["message"]
        ).strip()
        if len(message) < 10:
            raise forms.ValidationError(
                "El mensaje debe tener al menos 10 caracteres."
            )
        if len(message) > 3000:
            raise forms.ValidationError(
                "El mensaje no puede superar los 3000 caracteres."
            )
        return message
