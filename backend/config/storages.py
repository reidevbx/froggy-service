"""
GoogleCloudStorage extensions suitable for handing Django's
Static and Media files.
In addition to
https://django-storages.readthedocs.io/en/latest/backends/gcloud.html
"""
from django.conf import settings
from storages.backends.gcloud import GoogleCloudStorage
from urllib.parse import urljoin

# 憑證改走 Application Default Credentials（Cloud Run 內建 service account）。
# django-storages 未指定 credentials 時自動使用 ADC，免掛 secret 檔。


class MediaStorage(GoogleCloudStorage):
    """GoogleCloudStorage suitable for Django's Media files."""
    project_id = settings.GS_PROJECT_ID
    bucket_name = settings.GS_MEDIA_BUCKET
    auto_create_bucket = True

    def __init__(self, *args, **kwargs):
        if not settings.MEDIA_URL:
            raise Exception('MEDIA_URL has not been configured')
        super().__init__(*args, **kwargs)

    def url(self, name):
        """.url that doesn't call Google."""
        return urljoin(settings.MEDIA_URL, name)
