from django.conf import settings
from google.oauth2 import service_account
from storages.backends.gcloud import GoogleCloudStorage


class _CaseStorage(GoogleCloudStorage):
    project_id = settings.GS_PROJECT_ID
    credentials = service_account.Credentials.from_service_account_file(settings.DEFAULT_SA_PATH)
    bucket_name = settings.GS_CASE_BUCKET
    auto_create_bucket = True


class _TempStorage(GoogleCloudStorage):
    project_id = settings.GS_PROJECT_ID
    credentials = service_account.Credentials.from_service_account_file(settings.DEFAULT_SA_PATH)
    bucket_name = settings.GS_TEMP_BUCKET
    auto_create_bucket = True


# 與 local 變體一致，暴露 callable storage，讓 FileField(storage=case_storage)
# 在 migration 中只序列化函式路徑。
def case_storage():
    return _CaseStorage()


def temp_storage():
    return _TempStorage()
