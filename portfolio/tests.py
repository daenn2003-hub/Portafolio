from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import ContactMessage

VALID_CONTACT_DATA = {
    "name": "María López",
    "email": "maria@example.com",
    "subject": "Propuesta de colaboración",
    "message": "Hola Daniel, me gustaría conversar sobre un proyecto web.",
}


class HomeViewTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "portfolio/index.html")
        self.assertContains(response, "Daniel Álvarez")
        self.assertContains(response, 'id="proyectos"')
        self.assertContains(response, 'id="stack"')
        self.assertContains(response, 'id="contacto"')

    def test_home_page_includes_contact_form(self):
        response = self.client.get(reverse("home"))

        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, 'action="{}"'.format(reverse("contact")))


class ContactViewTests(TestCase):
    def setUp(self):
        mail.outbox = []

    def test_contact_only_accepts_post(self):
        response = self.client.get(reverse("contact"))
        self.assertEqual(response.status_code, 405)

    @override_settings(
        CONTACT_EMAIL="daniel@example.com",
        DEFAULT_FROM_EMAIL="portafolio@example.com",
        MAILERS={
            "default": {
                "BACKEND": "django.core.mail.backends.locmem.EmailBackend",
            }
        },
    )
    def test_valid_message_is_saved_and_notified(self):
        response = self.client.post(
            reverse("contact"), VALID_CONTACT_DATA, follow=True
        )

        self.assertRedirects(
            response,
            reverse("home") + "#contacto",
            fetch_redirect_response=True,
        )
        self.assertContains(response, "Tu mensaje se envió correctamente")

        contact_message = ContactMessage.objects.get()
        self.assertEqual(contact_message.name, "María López")
        self.assertEqual(contact_message.email, "maria@example.com")
        self.assertFalse(contact_message.is_read)

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["daniel@example.com"])
        self.assertIn("María López", mail.outbox[0].body)
        self.assertIn(VALID_CONTACT_DATA["message"], mail.outbox[0].body)

    @override_settings(
        CONTACT_EMAIL="",
        MAILERS={
            "default": {
                "BACKEND": "django.core.mail.backends.locmem.EmailBackend",
            }
        },
    )
    def test_message_is_saved_when_no_notification_email_is_configured(self):
        response = self.client.post(
            reverse("contact"), VALID_CONTACT_DATA, follow=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 0)

    def test_invalid_message_is_not_saved(self):
        response = self.client.post(
            reverse("contact"),
            {
                "name": "A",
                "email": "correo-invalido",
                "subject": "",
                "message": "Corto",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertContains(response, "Revisa los campos marcados")
        self.assertContains(response, "El nombre es demasiado corto.")
        self.assertContains(response, "El mensaje debe tener al menos 10 caracteres.")

    def test_honeypot_submissions_are_discarded(self):
        data = dict(VALID_CONTACT_DATA)
        data["website"] = "https://spam.example.com"

        response = self.client.post(reverse("contact"), data, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertContains(response, "Tu mensaje se envió correctamente")

    def test_contact_page_returns_to_home_anchor(self):
        response = self.client.post(reverse("contact"), VALID_CONTACT_DATA)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("home") + "#contacto")
