"""Utilidades para validar las imágenes que se guardan en MongoDB."""

MAX_PROFILE_PHOTO_BYTES = 5 * 1024 * 1024

ALLOWED_IMAGE_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/gif",
}


def sniff_image_type(data: bytes) -> str | None:
    """Detecta el tipo real de una imagen por sus bytes de cabecera.

    No se confía en la extensión ni en el ``Content-Type`` que envía el
    cliente: solo se aceptan formatos de imagen conocidos.
    """

    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None
