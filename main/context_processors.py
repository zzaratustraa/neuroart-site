from django.db.utils import (
    OperationalError,
    ProgrammingError,
)

from .models import SiteSettings


def site_settings(request):
    try:
<<<<<<< HEAD
        # Берем конкретную запись с ID=1, а не первую попавшуюся
        settings_object = SiteSettings.objects.get(pk=1)
    except SiteSettings.DoesNotExist:
        settings_object = SiteSettings()
    except (OperationalError, ProgrammingError):
=======
        settings_object = (
            SiteSettings.objects.first()
            or SiteSettings()
        )

    except (
        OperationalError,
        ProgrammingError,
    ):
>>>>>>> 155416ae4134da1359fbc9c62c42e06073423327
        settings_object = SiteSettings()

    return {
        "site_settings": settings_object,
    }
<<<<<<< HEAD
=======

>>>>>>> 155416ae4134da1359fbc9c62c42e06073423327
