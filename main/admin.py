from django import forms
from django.contrib import admin, messages
from django.contrib.admin.widgets import (
    AdminSplitDateTime,
)

from .models import (
    Appointment,
    CarouselImage,
    Review,
    Service,
    SiteSettings,
    Specialist,
)


# -------------------------
# НАСТРОЙКИ САЙТА
# -------------------------

@admin.register(SiteSettings)
class SiteSettingsAdmin(
    admin.ModelAdmin
):
    fieldsets = (
        (
            "Основная информация",
            {
                "fields": (
                    "site_name",
                    "tagline",
                )
            },
        ),
        (
            "Контакты",
            {
                "fields": (
                    "phone",
                    "email",
                    "address",
                    "working_hours",
                    "map_url",
                )
            },
        ),
        (
            "Социальные сети",
            {
                "fields": (
                    "telegram_url",
                    "instagram_url",
                    "vk_url",
                    "whatsapp_url",
                )
            },
        ),
    )

    def has_add_permission(
        self,
        request,
    ):
        return not SiteSettings.objects.exists()

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):
        return False


# -------------------------
# СПЕЦИАЛИСТЫ
# -------------------------

@admin.register(Specialist)
class SpecialistAdmin(
    admin.ModelAdmin
):
    list_display = (
        "name",
        "direction",
        "is_active",
        "order",
    )

    list_editable = (
        "is_active",
        "order",
    )

    list_filter = (
        "direction",
        "is_active",
    )

    search_fields = (
        "name",
        "bio",
    )

    ordering = (
        "order",
        "name",
    )


# -------------------------
# УСЛУГИ
# -------------------------

@admin.register(Service)
class ServiceAdmin(
    admin.ModelAdmin
):
    list_display = (
        "name",
        "specialist",
        "service_type",
        "base_price",
        "trial_price",
        "duration_minutes",
        "is_active",
    )

    list_editable = (
        "base_price",
        "trial_price",
        "is_active",
    )

    list_filter = (
        "service_type",
        "specialist",
        "is_active",
    )

    search_fields = (
        "name",
        "description",
        "specialist__name",
    )

    autocomplete_fields = (
        "specialist",
    )

    ordering = (
        "order",
        "name",
    )


# -------------------------
# ФОРМА ЗАПИСИ В АДМИНКЕ
# -------------------------

class AppointmentAdminForm(
    forms.ModelForm
):
    class Meta:
        model = Appointment
        fields = "__all__"

        widgets = {
            "appointment_date": (
                AdminSplitDateTime()
            )
        }


# -------------------------
# ДЕЙСТВИЯ С ЗАПИСЯМИ
# -------------------------

@admin.action(
    description=(
        "Подтвердить выбранные записи"
    )
)
def confirm_appointments(
    modeladmin,
    request,
    queryset,
):
    updated = (
        queryset
        .exclude(
            status=(
                Appointment.Status.CANCELLED
            )
        )
        .update(
            status=(
                Appointment.Status.CONFIRMED
            )
        )
    )

    modeladmin.message_user(
        request,
        (
            f"Подтверждено записей: "
            f"{updated}."
        ),
        level=messages.SUCCESS,
    )


@admin.action(
    description=(
        "Отменить выбранные записи"
    )
)
def cancel_appointments(
    modeladmin,
    request,
    queryset,
):
    updated = queryset.update(
        status=Appointment.Status.CANCELLED
    )

    modeladmin.message_user(
        request,
        (
            f"Отменено записей: "
            f"{updated}."
        ),
        level=messages.WARNING,
    )


# -------------------------
# ЗАПИСИ КЛИЕНТОВ
# -------------------------

@admin.register(Appointment)
class AppointmentAdmin(
    admin.ModelAdmin
):
    form = AppointmentAdminForm

    list_display = (
        "appointment_date",
        "client",
        "specialist",
        "service",
        "appointment_type",
        "status",
        "price_at_booking",
    )

    list_filter = (
        "status",
        "appointment_type",
        "specialist",
        (
            "appointment_date",
            admin.DateFieldListFilter,
        ),
    )

    search_fields = (
        "client__username",
        "client__first_name",
        "client__email",
        "service__name",
        "specialist__name",
    )

    autocomplete_fields = (
        "client",
        "service",
    )

    readonly_fields = (
        "specialist",
        "created_at",
        "updated_at",
    )

    date_hierarchy = "appointment_date"

    ordering = (
        "-appointment_date",
    )

    actions = (
        confirm_appointments,
        cancel_appointments,
    )


# -------------------------
# ОТЗЫВЫ
# -------------------------

@admin.register(Review)
class ReviewAdmin(
    admin.ModelAdmin
):
    list_display = (
        "author",
        "rating",
        "created_at",
    )

    list_filter = (
        "rating",
        "created_at",
    )

    search_fields = (
        "author__username",
        "author__first_name",
        "text",
    )

    readonly_fields = (
        "created_at",
    )

    ordering = (
        "-created_at",
    )


# -------------------------
# ФОТОГРАФИИ КАРУСЕЛИ
# -------------------------

@admin.register(CarouselImage)
class CarouselImageAdmin(
    admin.ModelAdmin
):
    list_display = (
        "title",
        "placement",
        "order",
        "is_active",
    )

    list_editable = (
        "order",
        "is_active",
    )

    list_filter = (
        "placement",
        "is_active",
    )

    ordering = (
        "placement",
        "order",
        "pk",
    )


# -------------------------
# НАЗВАНИЯ АДМИН-ПАНЕЛИ
# -------------------------

admin.site.site_header = (
    "НейроАрт Терапия — управление"
)

admin.site.site_title = (
    "НейроАрт"
)

admin.site.index_title = (
    "Панель управления"
)

