from django.db.utils import (
    OperationalError,
    ProgrammingError,
)

from .models import SiteSettings


def site_settings(request):
    try:
        settings_object = (
            SiteSettings.objects.first()
            or SiteSettings()
        )

    except (
        OperationalError,
        ProgrammingError,
    ):
        settings_object = SiteSettings()

    return {
        "site_settings": settings_object,
    }

