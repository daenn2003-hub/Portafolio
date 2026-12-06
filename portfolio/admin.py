from django.contrib import admin

from .models import ContactMessage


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
