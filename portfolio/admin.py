import base64

from django import forms
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .images import MAX_PROFILE_PHOTO_BYTES, sniff_image_type
from .models import ContactMessage, ProfilePhoto


class ProfilePhotoAdminForm(forms.ModelForm):
    """Permite subir la foto desde el admin y la guarda como base64."""

    upload = forms.FileField(
        required=False,
        label="Subir nueva foto",
        help_text="JPEG, PNG, WebP o GIF. Máximo 5 MB.",
        widget=forms.ClearableFileInput(
            attrs={
                "accept": "image/jpeg,image/png,image/webp,image/gif",
            }
        ),
    )

    class Meta:
        model = ProfilePhoto
        fields = ("alt_text",)

    def clean(self):
        cleaned_data = super().clean()

        if not self.instance.pk and not cleaned_data.get("upload"):
            raise forms.ValidationError(
                "Sube una imagen para crear la foto de perfil."
            )

        return cleaned_data

    def clean_upload(self):
        upload = self.cleaned_data.get("upload")
        if not upload:
            return upload

        if upload.size > MAX_PROFILE_PHOTO_BYTES:
            raise forms.ValidationError(
                "La imagen no puede superar los 5 MB."
            )

        data = upload.read()
        content_type = sniff_image_type(data)

        if not content_type:
            raise forms.ValidationError(
                "El archivo no es una imagen válida "
                "(JPEG, PNG, WebP o GIF)."
            )

        if len(data) > MAX_PROFILE_PHOTO_BYTES:
            raise forms.ValidationError(
                "La imagen no puede superar los 5 MB."
            )

        self.instance.image_base64 = base64.b64encode(data).decode("ascii")
        self.instance.content_type = content_type
        self.instance.byte_size = len(data)
        return upload


@admin.register(ProfilePhoto)
class ProfilePhotoAdmin(admin.ModelAdmin):
    form = ProfilePhotoAdminForm
    fields = (
        "alt_text",
        "upload",
        "preview",
        "content_type",
        "byte_size",
        "updated_at",
    )
    readonly_fields = ("preview", "content_type", "byte_size", "updated_at")
    list_display = ("alt_text", "content_type", "byte_size", "updated_at")

    class Media:
        css = {"all": ("admin/css/profile_photo.css",)}

    @admin.display(description="Vista previa")
    def preview(self, obj):
        if not obj or not obj.image_base64:
            return "Sin foto"
        version = int(obj.updated_at.timestamp()) if obj.updated_at else 0
        return format_html(
            '<img src="{}?v={}" alt="" class="profile-photo-preview">',
            reverse("profile_photo"),
            version,
        )

    def has_add_permission(self, request):
        return not ProfilePhoto.objects.exists()

    def save_model(self, request, obj, form, change):
        obj.site_key = "default"
        super().save_model(request, obj, form, change)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "created_at", "is_read")
    list_filter = ("is_read", "created_at")
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"
    list_per_page = 25
    actions = ("mark_as_read",)

    @admin.action(description="Marcar como leídos")
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(
            request,
            f"{updated} mensaje(s) marcados como leídos correctamente.",
        )


admin.site.site_header = "Portafolio de Daniel Álvarez"
admin.site.site_title = "Portafolio"
admin.site.index_title = "Administración del portafolio"
