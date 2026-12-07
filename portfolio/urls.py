from django.conf import settings
from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("contacto/", views.contact, name="contact"),
    path("foto-perfil/", views.profile_photo, name="profile_photo"),
    path(
        "favicon.ico",
        RedirectView.as_view(
            url=f"{settings.STATIC_URL}images/favicon.svg",
            permanent=True,
        ),
        name="favicon",
    ),
    path("robots.txt", views.robots_txt, name="robots"),
]
