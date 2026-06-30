import firebase_admin
from firebase_admin import credentials, delete_app
from contextlib import contextmanager
from django.conf import settings


@contextmanager
def firebase_app(credential_path=None):
    # 預設走 Application Default Credentials（Cloud Run 內建 service account）；
    # 若顯式提供 credential_path（或設 settings.FIREBASE_SA_PATH）則用憑證檔，方便本機。
    credential_path = credential_path or settings.FIREBASE_SA_PATH
    cred = credentials.Certificate(credential_path) if credential_path else credentials.ApplicationDefault()
    app = firebase_admin.initialize_app(cred)
    try:
        yield app
    except Exception as e:
        raise e
    finally:
        delete_app(app)
