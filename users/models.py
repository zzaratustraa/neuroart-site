from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="Пользователь",
    )

    phone = models.CharField(
        "Телефон",
        max_length=24,
        blank=True,
    )

    class Meta:
        verbose_name = "профиль"
        verbose_name_plural = "профили"

    def __str__(self):
        return (
            f"Профиль "
            f"{self.user.get_full_name() or self.user.username}"
        )



