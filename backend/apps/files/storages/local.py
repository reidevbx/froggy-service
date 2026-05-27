import os
from django.conf import settings
from django.core.files.storage import FileSystemStorage


def _build_storage(relative):
    location = os.path.join(settings.MEDIA_ROOT, relative)
    base_url = os.path.join(settings.MEDIA_URL, relative)
    if not os.path.exists(location):
        os.makedirs(location)
    return FileSystemStorage(location=location, base_url=base_url)


# 改為 callable storage：FileField(storage=case_storage) 傳函式參照，
# migration 只序列化函式路徑而非展開的絕對路徑，避免將環境相關路徑寫死進 migration。
# （Django 3.1+ 支援 FileField 的 callable storage。）
def case_storage():
    return _build_storage('case-files')


def temp_storage():
    return _build_storage('temp-files')
