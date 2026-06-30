"""
Django settings for froggy-service project.

For more information on this file, see
https://docs.djangoproject.com/en/dev/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/dev/ref/settings/
"""
import environ
import datetime

from django.utils.translation import gettext_lazy as _

# 注入 Django 4.0 已移除的別名（ugettext/force_text 等），相容無維護的第三方
# 套件（如 django-fsm-admin 1.2.4）。須在任何 app 載入前執行。
from config import compat
compat.apply()

ROOT_DIR = environ.Path(__file__) - 2

# Load operating system environment variables and then prepare to use them
env = environ.Env()

# APP CONFIGURATION
# ------------------------------------------------------------------------------
DJANGO_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.postgres',
    'django.contrib.sites',
    'django.contrib.admin',
]

THIRD_PARTY_APPS = [
    'corsheaders',
    'rest_framework',
    'ckeditor',
    'storages',
    'fsm_admin',
    'drf_yasg',
    'tagulous',
]

LOCAL_APPS = [
    'apps.users.apps.UsersConfig',
    'apps.cases.apps.CasesConfig',
    'apps.files.apps.FilesConfig',
    'apps.arranges.apps.ArrangesConfig',
    'apps.mails.apps.MailsConfig',
    'apps.marquees.apps.MarqueesConfig',
]

# See: https://docs.djangoproject.com/en/dev/ref/settings/#installed-apps
INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# MIDDLEWARE CONFIGURATION
# ------------------------------------------------------------------------------
MIDDLEWARE = [
    'config.middlewares.HealthCheckMiddleware',
    'django.middleware.security.SecurityMiddleware',
    # whitenoise 緊接 SecurityMiddleware，讓 Django 自己 serve admin static（免 GCS static bucket）
    'whitenoise.middleware.WhiteNoiseMiddleware',
    # corsheaders 須在 CommonMiddleware 之前，放行前端（Cloudflare Pages）跨網域呼叫
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# DEBUG
# ------------------------------------------------------------------------------
# See: https://docs.djangoproject.com/en/dev/ref/settings/#debug
DEBUG = env.bool('DEBUG')
SECRET_KEY = env.str('SECRET_KEY')

# DOMAINS
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['*'])
DOMAIN = env.str('DOMAIN')

# CORS
# ------------------------------------------------------------------------------
# 前後端分離部署（前端 Cloudflare Pages、後端 Cloud Run）需放行前端網域跨來源呼叫。
# dev 走 Vite proxy 同源，不需設此值。production 填前端正式網域，例如：
#   CORS_ALLOWED_ORIGINS=https://froggy.pages.dev,https://your-domain.tw
CORS_ALLOWED_ORIGINS = env.list('CORS_ALLOWED_ORIGINS', default=[])

# EMAIL CONFIGURATION
# ------------------------------------------------------------------------------
EMAIL_PORT = env.int('EMAIL_PORT', default='1025')
EMAIL_HOST = env.str('EMAIL_HOST', default='mailhog')
EMAIL_HOST_USER = env.str('EMAIL_HOST_USER', default='')
SERVER_EMAIL = env.str('SERVER_EMAIL', default='')
SERVER_EMAIL_NAME = '選服魔鏡號'

# MANAGER CONFIGURATION
# ------------------------------------------------------------------------------
# See: https://docs.djangoproject.com/en/dev/ref/settings/#admins
ADMINS = [
    ('ssivart', 'travishen.tw@gmail.com'),
]

# See: https://docs.djangoproject.com/en/dev/ref/settings/#managers
MANAGERS = ADMINS

# DATABASE CONFIGURATION
# ------------------------------------------------------------------------------
# See: https://docs.djangoproject.com/en/dev/ref/settings/#databases
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env.str('POSTGRES_DB'),
        'USER': env.str('POSTGRES_USER'),
        'PASSWORD': env.str('POSTGRES_PASSWORD'),
        'HOST': env.str('POSTGRES_HOST'),
        # PORT 可配置；serverless Postgres（Neon/Supabase）多為 5432。
        'PORT': env.int('POSTGRES_PORT', default=5432),
        # serverless Postgres 需 TLS，設 POSTGRES_SSLMODE=require；本機 docker-compose 用 disable。
        'OPTIONS': {
            'sslmode': env.str('POSTGRES_SSLMODE', default='disable'),
        },
    },
}

# GENERAL CONFIGURATION
# ------------------------------------------------------------------------------
# Local time zone for this installation. Choices can be found here:
# http://en.wikipedia.org/wiki/List_of_tz_zones_by_name
# although not all choices may be available on all operating systems.
# In a Windows environment this must be set to your system time zone.
TIME_ZONE = 'Asia/Taipei'

# See: https://docs.djangoproject.com/en/dev/ref/settings/#language-code
LANGUAGE_CODE = 'zh-hant'

# See: https://docs.djangoproject.com/en/dev/ref/settings/#use-i18n
USE_I18N = True

# See: https://docs.djangoproject.com/en/dev/ref/settings/#use-tz
USE_TZ = True

# See: https://docs.djangoproject.com/en/2.1/topics/i18n/translation/
LOCALE_PATHS = [
    str(ROOT_DIR('locale')),
]

# See: https://docs.djangoproject.com/en/1.9/ref/settings/#date-format
DATE_FORMAT = '%Y/%m/%d'

# See: https://docs.djangoproject.com/en/1.9/ref/settings/#datetime-format
DATETIME_FORMAT = '%Y/%m/%d %H:%M'

# STATIC FILE CONFIGURATION
# ------------------------------------------------------------------------------
# See: https://docs.djangoproject.com/en/dev/ref/settings/#static-root
STATIC_ROOT = str(ROOT_DIR('staticfiles'))

# See: https://docs.djangoproject.com/en/dev/ref/settings/#static-url
STATIC_URL = '/staticfiles/'

# See:
# https://docs.djangoproject.com/en/dev/ref/contrib/staticfiles/#std:setting-STATICFILES_DIRS
STATICFILES_DIRS = [
    str(ROOT_DIR('static')),
]

# See:
# https://docs.djangoproject.com/en/dev/ref/contrib/staticfiles/#staticfiles-finders
STATICFILES_FINDERS = [
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
]

# MEDIA CONFIGURATION
# ------------------------------------------------------------------------------
# See: https://docs.djangoproject.com/en/dev/ref/settings/#media-root
MEDIA_ROOT = str(ROOT_DIR('media'))

# See: https://docs.djangoproject.com/en/dev/ref/settings/#media-url
MEDIA_URL = '/media/'

# URL Configuration
# ------------------------------------------------------------------------------
ROOT_URLCONF = 'config.urls'

# See: https://docs.djangoproject.com/en/dev/ref/settings/#wsgi-application
WSGI_APPLICATION = 'config.wsgi.application'

# TEMPLATE CONFIGURATION
# ------------------------------------------------------------------------------
# See: https://docs.djangoproject.com/en/dev/ref/settings/#templates
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': STATICFILES_DIRS + [
            str(ROOT_DIR('templates')),
        ],
        'OPTIONS': {
            'debug': DEBUG,
            'loaders': [
                'django.template.loaders.filesystem.Loader',
                'django.template.loaders.app_directories.Loader',
            ],
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.template.context_processors.i18n',
                'django.template.context_processors.media',
                'django.template.context_processors.static',
                'django.template.context_processors.tz',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# SITE FRAMEWORK
# ------------------------------------------------------------------------------
# See https://docs.djangoproject.com/en/2.1/ref/contrib/sites/
SITE_ID = 1

# DEFAULT PRIMARY KEY FIELD TYPE
# ------------------------------------------------------------------------------
# Django 3.2 起預設改為 BigAutoField；既有資料表的 PK 為 AutoField（integer），
# 明確設為 AutoField 以維持現狀、避免產生變更 PK 型別的 migration。
DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'

# PASSWORD STORAGE SETTINGS
# ------------------------------------------------------------------------------
# See https://docs.djangoproject.com/en/dev/ref/settings/#password-hashers
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
    'django.contrib.auth.hashers.BCryptPasswordHasher',
]

# PASSWORD VALIDATION
# ------------------------------------------------------------------------------
# See:
# https://docs.djangoproject.com/en/dev/ref/settings/#auth-password-validators
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 8,
        },
    },
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},

]

# AUTHENTICATION CONFIGURATION
# ------------------------------------------------------------------------------
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
]

# Custom user app defaults
# Select the correct user model
AUTH_USER_MODEL = 'users.User'

# DJANGO REST FRAMEWORK
# ------------------------------------------------------------------------------
REST_FRAMEWORK = {
    'UPLOADED_FILES_USE_URL': False,
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAdminUser',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
        'rest_framework.parsers.FormParser',
        'rest_framework.parsers.MultiPartParser',
        'rest_framework.parsers.FileUploadParser',
    ],
}


# Cache
# ------------------------------------------------------------------------------
# 用 Django 內建 DatabaseCache，免額外 Redis 服務（Cloud Run 無狀態、跨實例共享）。
# cache table 由 `python manage.py createcachetable` 建立。
# 日後若需更高效/即時的快取，可改回 Redis（Memorystore / Upstash）。
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'froggy_cache',
    }
}


# SENTRY (sentry-sdk)
# ------------------------------------------------------------------------------
# See https://docs.sentry.io/platforms/python/integrations/django/
SENTRY_DSN = env.str('SENTRY_DSN', default='')
if SENTRY_DSN:
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration

    sentry_sdk.init(
        dsn=SENTRY_DSN,
        integrations=[DjangoIntegration()],
        # 預設只擷取 ERROR 以上，與原 raven 設定一致
        send_default_pii=False,
    )

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'root': {
        'level': 'WARNING',
        'handlers': ['console'],
    },
    'formatters': {
        'verbose': {
            'format': '%(levelname)s %(asctime)s %(module)s '
                      '%(process)d %(thread)d %(message)s',
        },
    },
    'handlers': {
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'mail_admins': {
            'level': 'ERROR',
            'class': 'django.utils.log.AdminEmailHandler',
            'include_html': True,
        },
    },
    'loggers': {
        'django.db.backends': {
            'level': 'ERROR',
            'handlers': ['console'],
            'propagate': False,
        },
        'django.security.DisallowedHost': {
            'level': 'ERROR',
            'handlers': ['console'],
            'propagate': False,
        },
        'django.request': {
            'handlers': ['console', 'mail_admins'],
            'level': 'ERROR',
            'propagate': True,
        },
        'apps': {
            'handlers': ['console', 'mail_admins'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}

# INITIAL DATA
# ------------------------------------------------------------------------------
# See https://docs.djangoproject.com/en/2.1/howto/initial-data/
FIXTURE_DIRS = (
    str(ROOT_DIR('fixtures')),
    str(ROOT_DIR('fixtures/cases')),
    str(ROOT_DIR('fixtures/arranges')),
    str(ROOT_DIR('fixtures/mails')),
    str(ROOT_DIR('fixtures/auth')),
    str(ROOT_DIR('fixtures/marquees')),
)

# Google Service Account

DEFAULT_SA_PATH = env.str('DEFAULT_SA_PATH', default='')
FIREBASE_SA_PATH = env.str('FIREBASE_SA_PATH', default='')

# Cloud Storage
# ------------------------------------------------------------------------------
# See: https://django-storages.readthedocs.io/en/latest/

USE_GCS = env.bool('USE_GCS', default=False)

# Static（admin 後台靜態檔）一律由 whitenoise serve，免 GCS static bucket。
# 用非 manifest 的壓縮版：vendored 第三方 static（如 highcharts）缺 sourcemap，
# ManifestStaticFilesStorage 會嚴格檢查引用而中斷 collectstatic；admin static 不需
# hash cache-busting，CompressedStaticFilesStorage 仍提供 gzip 與 cache header。
STATICFILES_STORAGE = 'whitenoise.storage.CompressedStaticFilesStorage'

if USE_GCS:
    # Media（使用者上傳的案件附件）須持久化到 GCS——Cloud Run 無狀態，本地檔會遺失。
    # static 不走 GCS（改用 whitenoise），故此處只設 media 與 case/temp bucket。
    DEFAULT_FILE_STORAGE = 'config.storages.MediaStorage'
    GS_PROJECT_ID = env.str('GS_PROJECT_ID')
    GS_MEDIA_BUCKET = env.str('GS_MEDIA_BUCKET')
    MEDIA_URL = f'https://{GS_MEDIA_BUCKET}.storage.googleapis.com/'
    GS_CASE_BUCKET = env.str('GS_CASE_BUCKET')
    GS_TEMP_BUCKET = env.str('GS_TEMP_BUCKET')

FILE_LIMIT_CASE = 5
FILE_LIMIT_PER_FILE = 10485760
FILE_LIMIT_PER_CASE = FILE_LIMIT_PER_FILE * FILE_LIMIT_CASE
FILE_LIMIT_PER_DAY = FILE_LIMIT_PER_CASE * 10


# ADMIN
# ------------------------------------------------------------------------------
# 拆除 django-suit 後改用 Django 原生 admin；自訂站名沿用原 SUIT_CONFIG 的 ADMIN_NAME。
admin_site_header = "Froggy's Service"

# JWT
# ------------------------------------------------------------------------------
# See: https://jpadilla.github.io/django-rest-framework-jwt/#additional-settings
JWT_AUTH = {
    'JWT_EXPIRATION_DELTA': datetime.timedelta(minutes=env.float('JWT_EXPIRATION_DELTA_MINUTES', default=120)),
}


# SWAGGER
# ------------------------------------------------------------------------------
# See: https://drf-yasg.readthedocs.io/en/stable/settings.html
SWAGGER_SETTINGS = {
    'USE_SESSION_AUTH': False,
    'SECURITY_DEFINITIONS': {
        'basic': {
          'type': 'apiKey',
          'name': 'API Key',
          'in': 'header',
        },
    },
    'DEFAULT_FIELD_INSPECTORS': [
        'drf_yasg.inspectors.CamelCaseJSONFilter',
        'drf_yasg.inspectors.InlineSerializerInspector',
        'drf_yasg.inspectors.RelatedFieldInspector',
        'drf_yasg.inspectors.ChoiceFieldInspector',
        'drf_yasg.inspectors.FileFieldInspector',
        'drf_yasg.inspectors.DictFieldInspector',
        'drf_yasg.inspectors.SimpleFieldInspector',
        'drf_yasg.inspectors.StringDefaultFieldInspector',
    ],
}


# SESSIONS
# ------------------------------------------------------------------------------
# See: https://docs.djangoproject.com/en/dev/ref/settings/#sessions
SESSION_COOKIE_AGE = 120 * 60


# Sendgrid API
# ------------------------------------------------------------------------------
# See: https://github.com/sendgrid/sendgrid-python
USE_SENDGRID = env.bool('USE_SENDGRID', default=False)
if USE_SENDGRID:
    EMAIL_HOST = 'smtp.sendgrid.net'
    EMAIL_USE_TLS = True
    EMAIL_BACKEND = 'sendgrid_backend.SendgridBackend'
    SENDGRID_API_KEY = env.str('SENDGRID_API_KEY')
    SENDGRID_SANDBOX_MODE_IN_DEBUG = DEBUG

# Slack API
# ------------------------------------------------------------------------------
# See: https://github.com/slackapi/python-slackclient
SLACK_BOT_USER_TOKEN = env.str('SLACK_BOT_USER_TOKEN', default='')
