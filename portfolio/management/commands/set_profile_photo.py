import base64
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from portfolio.images import MAX_PROFILE_PHOTO_BYTES, sniff_image_type
from portfolio.models import ProfilePhoto


class Command(BaseCommand):
    help = "Guarda una foto de perfil en MongoDB como base64."

    def add_arguments(self, parser):
        parser.add_argument(
            "path",
            help="Ruta del archivo de imagen (JPEG, PNG, WebP o GIF).",
        )
        parser.add_argument(
            "--alt",
            default="Daniel Álvarez",
            help="Texto alternativo de la imagen.",
        )

    def handle(self, *args, **options):
        path = Path(options["path"]).expanduser()

        if not path.is_file():
            raise CommandError(f"No existe el archivo: {path}")

        if path.stat().st_size > MAX_PROFILE_PHOTO_BYTES:
            raise CommandError("La imagen no puede superar los 5 MB.")

        data = path.read_bytes()
        content_type = sniff_image_type(data)

        if not content_type:
            raise CommandError(
                "El archivo no es una imagen válida "
                "(JPEG, PNG, WebP o GIF)."
            )

        if len(data) > MAX_PROFILE_PHOTO_BYTES:
            raise CommandError("La imagen no puede superar los 5 MB.")

        encoded = base64.b64encode(data).decode("ascii")
        alt_text = options["alt"].strip()[:200] or "Daniel Álvarez"

        photo, created = ProfilePhoto.objects.update_or_create(
            site_key="default",
            defaults={
                "image_base64": encoded,
                "content_type": content_type,
                "byte_size": len(data),
                "alt_text": alt_text,
            },
        )

        # Solo debe existir una foto de perfil.
        ProfilePhoto.objects.exclude(pk=photo.pk).delete()

        action = "creada" if created else "actualizada"
        self.stdout.write(
            self.style.SUCCESS(
                f"Foto de perfil {action}: "
                f"{content_type}, {len(data)} bytes, "
                f"{len(encoded)} caracteres base64."
            )
        )
