"""Middlewares de seguridad propios del portafolio."""

from django.conf import settings
from django.shortcuts import render
from django.urls import NoReverseMatch, reverse

from .ratelimit import client_ip, is_rate_limited

PERMISSIONS_POLICY = (
    "accelerometer=(), "
    "camera=(), "
    "geolocation=(), "
    "gyroscope=(), "
    "magnetometer=(), "
    "microphone=(), "
    "payment=(), "
    "usb=()"
)


class SecurityHeadersMiddleware:
    """Añade cabeceras que Django no incluye de serie."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.headers.setdefault("Permissions-Policy", PERMISSIONS_POLICY)
        response.headers.setdefault(
            "Cross-Origin-Resource-Policy", "same-origin"
        )
        response.headers.setdefault(
            "X-Permitted-Cross-Domain-Policies", "none"
        )
        return response


class AdminLoginRateLimitMiddleware:
    """Limita los intentos de inicio de sesión en el panel de administración."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method == "POST":
            try:
                login_path = reverse("admin:login")
            except NoReverseMatch:
                login_path = None

            if login_path and request.path == login_path:
                key = f"admin-login:{client_ip(request)}"
                if is_rate_limited(key, settings.ADMIN_LOGIN_RATE_LIMITS):
                    return render(request, "429.html", status=429)

        return self.get_response(request)
