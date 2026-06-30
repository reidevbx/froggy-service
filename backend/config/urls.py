from django.conf.urls.static import static
from django.conf import settings
from django.urls import path, re_path
from django.contrib import admin
from django.conf.urls import include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

from config.api import api

# 原本以 suit_dashboard 的 DashboardSite 取代 admin 首頁顯示圖表儀表板；
# 拆除 django-suit 後改回 Django 原生 admin。圖表資料仍由 /api/cases/insights/* 提供。

schema_view = get_schema_view(
    openapi.Info(
        title="Froggy's Service API",
        default_version='v1',
        contact=openapi.Contact(email=settings.SERVER_EMAIL),
        license=openapi.License(name="MIT License"),
    ),
    url=settings.DOMAIN,
    public=False,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # admin 一律掛 /admin/。原本為了 K8s ingress 健康檢查（'/' 需 200）把 admin 掛在
    # root，但那會讓 admin 的 catch-all 攔截 /api/* 導向 login；改用 Cloud Run 後健康
    # 檢查走 /healthz（HealthCheckMiddleware 直接回 200），不再需要此 hack。
    path('admin/', admin.site.urls, name='admin'),
    path('api/', include(api.urls)),
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),
    path('api/swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger'),
    # OpenAPI schema：供 frontend-v2 的 openapi-typescript 自動生成 TS 型別使用。
    # drf-yasg 透過 URL pattern 的 (?P<format>\.json|\.yaml) capture 決定輸出格式。
    re_path(r'^api/swagger(?P<format>\.json|\.yaml)$', schema_view.without_ui(cache_timeout=0), name='schema-raw'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
