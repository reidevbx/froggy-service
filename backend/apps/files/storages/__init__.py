from django.conf import settings


if settings.USE_GCS:
    from .gcloud import case_storage, temp_storage

else:
    from .local import case_storage, temp_storage


__all__ = (
    'case_storage',
    'temp_storage',
)
