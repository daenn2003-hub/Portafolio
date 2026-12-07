import base64

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import ContactMessage, ProfilePhoto, RequestThrottle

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

    def test_robots_txt_blocks_admin(self):
        response = self.client.get(reverse("robots"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/plain")
        self.assertContains(response, "Disallow: /admin/")

    @override_settings(ADMIN_URL="panel-8f3a/")
    def test_robots_txt_uses_custom_admin_url(self):
        response = self.client.get(reverse("robots"))

        self.assertContains(response, "Disallow: /panel-8f3a/")

    @override_settings(DEBUG=False, ALLOWED_HOSTS=["testserver"])
    def test_custom_404_page(self):
        response = self.client.get("/esta-pagina-no-existe/")

        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")
        self.assertContains(response, "Esa página no existe", status_code=404)


class ContactViewTests(TestCase):
    def setUp(self):
        mail.outbox = []
        RequestThrottle.objects.all().delete()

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

    def test_subject_is_optional(self):
        data = dict(VALID_CONTACT_DATA)
        data["subject"] = ""

        response = self.client.post(reverse("contact"), data)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(ContactMessage.objects.get().subject, "")

    def test_html_in_name_is_rejected(self):
        data = dict(VALID_CONTACT_DATA)
        data["name"] = "<script>alert(1)</script>"

        response = self.client.post(reverse("contact"), data)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)
        self.assertContains(
            response, "El nombre contiene caracteres no permitidos."
        )

    def test_subject_newlines_are_removed(self):
        data = dict(VALID_CONTACT_DATA)
        data["subject"] = "Hola\r\nBcc: atacante@example.com"

        response = self.client.post(reverse("contact"), data)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            ContactMessage.objects.get().subject,
            "HolaBcc: atacante@example.com",
        )


class ContactRateLimitTests(TestCase):
    def setUp(self):
        RequestThrottle.objects.all().delete()

    @override_settings(
        CONTACT_EMAIL="",
        CONTACT_RATE_LIMITS=((2, 600),),
    )
    def test_contact_is_rate_limited_after_limit(self):
        for _ in range(2):
            response = self.client.post(
                reverse("contact"), VALID_CONTACT_DATA
            )
            self.assertEqual(response.status_code, 302)

        response = self.client.post(reverse("contact"), VALID_CONTACT_DATA)

        self.assertEqual(response.status_code, 429)
        self.assertTemplateUsed(response, "429.html")
        self.assertEqual(ContactMessage.objects.count(), 2)


class ProfilePhotoViewTests(TestCase):
    def setUp(self):
        ProfilePhoto.objects.all().delete()

    def test_placeholder_is_served_when_no_photo_exists(self):
        response = self.client.get(reverse("profile_photo"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/svg+xml")
        self.assertEqual(response["Cache-Control"], "no-store")

    def test_stored_photo_is_served_with_cache_headers(self):
        raw = b"\xff\xd8\xff\xe0" + b"foto" * 8
        ProfilePhoto.objects.create(
            site_key="default",
            image_base64=base64.b64encode(raw).decode("ascii"),
            content_type="image/jpeg",
            byte_size=len(raw),
            alt_text="Retrato",
        )

        response = self.client.get(reverse("profile_photo"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/jpeg")
        self.assertEqual(response.content, raw)
        self.assertIn("max-age=86400", response["Cache-Control"])
        self.assertTrue(response["ETag"])

        cached = self.client.get(
            reverse("profile_photo"),
            HTTP_IF_NONE_MATCH=response["ETag"],
        )
        self.assertEqual(cached.status_code, 304)

    def test_invalid_base64_returns_404(self):
        ProfilePhoto.objects.create(
            site_key="default",
            image_base64="esto-no-es-base64",
            content_type="image/jpeg",
        )

        response = self.client.get(reverse("profile_photo"))

        self.assertEqual(response.status_code, 404)

    def test_disallowed_content_type_returns_404(self):
        ProfilePhoto.objects.create(
            site_key="default",
            image_base64=base64.b64encode(b"<script>").decode("ascii"),
            content_type="text/html",
        )

        response = self.client.get(reverse("profile_photo"))

        self.assertEqual(response.status_code, 404)


class SecurityHeadersTests(TestCase):
    def test_csp_and_security_headers_are_present(self):
        response = self.client.get(reverse("home"))

        csp = response["Content-Security-Policy"]
        self.assertIn("default-src 'self'", csp)
        self.assertIn("script-src 'self' 'nonce-", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertIn("object-src 'none'", csp)
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertIn("camera=()", response["Permissions-Policy"])
        self.assertEqual(
            response["Cross-Origin-Resource-Policy"], "same-origin"
        )
        self.assertEqual(response["Referrer-Policy"], "same-origin")


class AdminTests(TestCase):
    """Comprueba que el admin de Django funciona sobre MongoDB."""

    def setUp(self):
        RequestThrottle.objects.all().delete()
        ProfilePhoto.objects.all().delete()
        self.admin_user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="clave-segura-de-prueba",
        )
        self.client.force_login(self.admin_user)

    def test_admin_index_loads(self):
        response = self.client.get(reverse("admin:index"))

        self.assertEqual(response.status_code, 200)

    def test_admin_login_with_username_and_password(self):
        self.client.logout()

        response = self.client.post(
            reverse("admin:login"),
            {
                "username": "admin",
                "password": "clave-segura-de-prueba",
                "next": reverse("admin:index"),
            },
        )

        self.assertRedirects(response, reverse("admin:index"))

    @override_settings(ADMIN_LOGIN_RATE_LIMITS=((1, 600),))
    def test_admin_login_is_rate_limited(self):
        self.client.logout()

        first = self.client.post(
            reverse("admin:login"),
            {"username": "admin", "password": "incorrecta"},
        )
        self.assertEqual(first.status_code, 200)

        second = self.client.post(
            reverse("admin:login"),
            {"username": "admin", "password": "incorrecta"},
        )
        self.assertEqual(second.status_code, 429)

    def test_message_changelist_loads(self):
        ContactMessage.objects.create(**VALID_CONTACT_DATA)

        response = self.client.get(
            reverse("admin:portfolio_contactmessage_changelist")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, VALID_CONTACT_DATA["name"])

    def test_profile_photo_admin_pages_load(self):
        photo = ProfilePhoto.objects.create(
            site_key="default",
            image_base64=base64.b64encode(b"foto").decode("ascii"),
            content_type="image/jpeg",
            byte_size=4,
        )

        changelist = self.client.get(
            reverse("admin:portfolio_profilephoto_changelist")
        )
        self.assertEqual(changelist.status_code, 200)

        change_page = self.client.get(
            reverse(
                "admin:portfolio_profilephoto_change",
                args=[photo.pk],
            )
        )
        self.assertEqual(change_page.status_code, 200)
        self.assertContains(change_page, "profile-photo-preview")
        self.assertContains(change_page, "admin/css/profile_photo.css")

    def test_mark_as_read_action(self):
        contact_message = ContactMessage.objects.create(**VALID_CONTACT_DATA)

        response = self.client.post(
            reverse("admin:portfolio_contactmessage_changelist"),
            {
                "action": "mark_as_read",
                "_selected_action": [str(contact_message.pk)],
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        contact_message.refresh_from_db()
        self.assertTrue(contact_message.is_read)
