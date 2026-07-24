from django.db import models
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models
from django.db.models import Q
from django.urls import reverse


class Direction(models.TextChoices):
    NEUROPSYCHOLOGY = (
        "neuro",
        "Нейропсихология",
    )

    ART_THERAPY = (
        "art",
        "Арт-терапия",
    )

class SiteSettings(models.Model):
    site_name = models.CharField(
        "Название сайта",
        max_length=120,
        default="НейроАрт Терапия",
    )

    tagline = models.CharField(
        "Краткое описание",
        max_length=255,
        default=(
            "Бережное пространство для развития, "
            "самопознания и внутренних изменений."
        ),
    )

    phone = models.CharField(
        "Телефон",
        max_length=30,
        default="+7 (928) 068-71-45",
    )

    email = models.EmailField(
        "Email",
        default="fontalchaka@mail.ru",
    )

    address = models.CharField(
        "Адрес",
        max_length=255,
        default="г. Владикавказ, ул. Леонова, 6А",
    )

    working_hours = models.CharField(
        "Режим работы",
        max_length=160,
        default="По предварительной записи",
    )

    telegram_url = models.URLField(
        "Telegram",
        blank=True,
    )

    instagram_url = models.URLField(
        "Instagram",
        blank=True,
    )

    vk_url = models.URLField(
        "ВКонтакте",
        blank=True,
    )

    whatsapp_url = models.URLField(
        "WhatsApp",
        blank=True,
        default="https://wa.me/79280687145",
    )

    map_url = models.URLField(
        "Ссылка на карту",
        blank=True,
        default=(
            "https://yandex.ru/maps/"
            "?text=Владикавказ%2C%20"
            "улица%20Леонова%2C%206А"
        ),
    )

    class Meta:
        verbose_name = "настройки сайта"
        verbose_name_plural = "настройки сайта"

    def __str__(self):
        return "Контакты и социальные сети"

    @property
    def phone_href(self):
        digits = "".join(
            symbol
            for symbol in self.phone
            if symbol.isdigit()
        )

        if self.phone.strip().startswith("+"):
            return f"+{digits}"

        return digits

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)



class Specialist(models.Model):
    name = models.CharField(
        "Имя",
        max_length=120,
    )

    photo = models.ImageField(
        "Фото",
        upload_to="specialists/",
        blank=True,
    )

    direction = models.CharField(
        "Направление",
        max_length=10,
        choices=Direction.choices,
    )

    bio = models.TextField(
        "О специалисте",
        blank=True,
    )

    is_active = models.BooleanField(
        "Показывать на сайте",
        default=True,
    )

    order = models.PositiveIntegerField(
        "Порядок",
        default=0,
    )

    class Meta:
        ordering = (
            "order",
            "name",
        )

        verbose_name = "специалист"
        verbose_name_plural = "специалисты"

    def __str__(self):
        return (
            f"{self.name} — "
            f"{self.get_direction_display()}"
        )

    def get_absolute_url(self):
        return reverse(
            "main:specialist_detail",
            kwargs={"pk": self.pk},
        )


class Service(models.Model):
    name = models.CharField(
        "Название",
        max_length=160,
    )

    specialist = models.ForeignKey(
        Specialist,
        on_delete=models.PROTECT,
        related_name="services",
        verbose_name="Специалист",
    )

    description = models.TextField(
        "Описание",
    )

    base_price = models.DecimalField(
        "Базовая цена",
        max_digits=10,
        decimal_places=2,
    )

    trial_price = models.DecimalField(
        "Цена пробной встречи",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=(
            "Оставьте пустым, чтобы "
            "использовать базовую цену."
        ),
    )

    duration_minutes = models.PositiveIntegerField(
        "Длительность, минут",
        default=60,
    )

    service_type = models.CharField(
        "Тип услуги",
        max_length=10,
        choices=Direction.choices,
    )

    is_active = models.BooleanField(
        "Доступна для записи",
        default=True,
    )

    order = models.PositiveIntegerField(
        "Порядок",
        default=0,
    )

    class Meta:
        ordering = (
            "order",
            "name",
        )

        verbose_name = "услуга"
        verbose_name_plural = "услуги"

    def __str__(self):
        return (
            f"{self.name} "
            f"({self.specialist.name})"
        )

    def clean(self):
        super().clean()

        if (
            self.specialist_id
            and self.service_type
            != self.specialist.direction
        ):
            raise ValidationError(
                {
                    "service_type": (
                        "Тип услуги должен совпадать "
                        "с направлением специалиста."
                    )
                }
            )

    def price_for_type(
        self,
        appointment_type: str,
    ) -> Decimal:
        if (
            appointment_type
            == Appointment.AppointmentType.PROBE
            and self.trial_price is not None
        ):
            return self.trial_price

        return self.base_price

    def get_absolute_url(self):
        return reverse(
            "main:service_detail",
            kwargs={"pk": self.pk},
        )


class Appointment(models.Model):
    class AppointmentType(models.TextChoices):
        PROBE = (
            "probe",
            "Пробная встреча",
        )

        MAIN = (
            "main",
            "Основной поток",
        )

    class Status(models.TextChoices):
        PENDING = (
            "pending",
            "Ожидает подтверждения",
        )

        CONFIRMED = (
            "confirmed",
            "Подтверждена",
        )

        CANCELLED = (
            "cancelled",
            "Отменена",
        )

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="appointments",
        verbose_name="Клиент",
    )

    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="appointments",
        verbose_name="Услуга",
    )

    specialist = models.ForeignKey(
        Specialist,
        on_delete=models.PROTECT,
        related_name="appointments",
        verbose_name="Специалист",
        editable=False,
    )

    appointment_date = models.DateTimeField(
        "Дата и время",
    )

    appointment_type = models.CharField(
        "Тип записи",
        max_length=10,
        choices=AppointmentType.choices,
    )

    status = models.CharField(
        "Статус",
        max_length=12,
        choices=Status.choices,
        default=Status.PENDING,
    )

    price_at_booking = models.DecimalField(
        "Цена при записи",
        max_digits=10,
        decimal_places=2,
    )

    created_at = models.DateTimeField(
        "Создана",
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        "Обновлена",
        auto_now=True,
    )

    class Meta:
        ordering = (
            "-appointment_date",
        )

        verbose_name = "запись"
        verbose_name_plural = "записи"

        constraints = [
            models.UniqueConstraint(
                fields=(
                    "specialist",
                    "appointment_date",
                ),
                condition=Q(
                    status__in=(
                        "pending",
                        "confirmed",
                    )
                ),
                name=(
                    "unique_active_"
                    "specialist_slot"
                ),
                violation_error_message=(
                    "Это время у специалиста "
                    "уже занято."
                ),
            )
        ]

    def __str__(self):
        return (
            f"{self.client} — "
            f"{self.service.name} — "
            f"{self.appointment_date:%d.%m.%Y %H:%M}"
        )

    def clean(self):
        super().clean()

        if self.service_id:
            if (
                self.specialist_id
                and self.specialist_id
                != self.service.specialist_id
            ):
                raise ValidationError(
                    {
                        "service": (
                            "Услуга не принадлежит "
                            "выбранному специалисту."
                        )
                    }
                )

            self.specialist = (
                self.service.specialist
            )

    def save(self, *args, **kwargs):
        if self.service_id:
            self.specialist_id = (
                self.service.specialist_id
            )

        super().save(*args, **kwargs)


class Review(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name="Автор",
    )

    text = models.TextField(
        "Текст",
    )

    rating = models.PositiveSmallIntegerField(
        "Оценка",
        validators=(
            MinValueValidator(1),
            MaxValueValidator(5),
        ),
    )

    created_at = models.DateTimeField(
        "Дата создания",
        auto_now_add=True,
    )

    class Meta:
        ordering = (
            "-created_at",
        )

        verbose_name = "отзыв"
        verbose_name_plural = "отзывы"

    def __str__(self):
        return (
            f"Отзыв {self.author} — "
            f"{self.rating}/5"
        )


class CarouselImage(models.Model):
    class Placement(models.TextChoices):
        HOME = (
            "home",
            "Главная страница",
        )

        ART_THERAPY = (
            "art",
            "Страница арт-терапии",
        )

    image = models.ImageField(
        "Изображение",
        upload_to="carousel/",
    )

    title = models.CharField(
        "Заголовок",
        max_length=160,
        blank=True,
    )

    caption = models.CharField(
        "Подпись",
        max_length=255,
        blank=True,
    )

    placement = models.CharField(
        "Место показа",
        max_length=10,
        choices=Placement.choices,
        default=Placement.HOME,
    )

    order = models.PositiveIntegerField(
        "Порядок",
        default=0,
    )

    is_active = models.BooleanField(
        "Показывать",
        default=True,
    )

    class Meta:
        ordering = (
            "placement",
            "order",
            "pk",
        )

        verbose_name = "фото карусели"
        verbose_name_plural = "фото карусели"

    def __str__(self):
        title = (
            self.title
            or f"Фото #{self.pk}"
        )

        return (
            f"{title} — "
            f"{self.get_placement_display()}"
        )

