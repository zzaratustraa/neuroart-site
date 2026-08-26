from django.db.utils import (
    OperationalError,
    ProgrammingError,
)

from .models import SiteSettings


def site_settings(request):
    try:
        # Берем конкретную запись с ID=1, а не первую попавшуюся
        settings_object = SiteSettings.objects.get(pk=1)
    except SiteSettings.DoesNotExist:
        settings_object = SiteSettings()
    except (OperationalError, ProgrammingError):
        settings_object = SiteSettings()

    return {
        "site_settings": settings_object,
    }
