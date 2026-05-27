"""vuetable 端點的 swagger 參數標註。

原本使用 DRF 已棄用的 coreapi/coreschema（ManualSchema），
改用 drf-yasg 原生的 openapi.Parameter，與本專案的 swagger 產生方式一致。
搭配 views 中的 @swagger_auto_schema(manual_parameters=vuetable_parameters) 使用。
"""
from drf_yasg import openapi

vuetable_parameters = [
    openapi.Parameter(
        'query', openapi.IN_QUERY,
        description='搜尋字串，篩選按案件標題/內容/類型/相關地址/地區/狀態、處理進度標題/內容',
        type=openapi.TYPE_STRING, default='',
    ),
    openapi.Parameter(
        'sort', openapi.IN_QUERY,
        description='排序欄位根據，id/state/type/create_time',
        type=openapi.TYPE_STRING, default='id',
    ),
    openapi.Parameter(
        'ascending', openapi.IN_QUERY,
        description='順逆排，asc/desc',
        type=openapi.TYPE_STRING, default='desc',
    ),
    openapi.Parameter(
        'limit', openapi.IN_QUERY,
        description='單頁回傳筆數',
        type=openapi.TYPE_NUMBER, default=10,
    ),
    openapi.Parameter(
        'page', openapi.IN_QUERY,
        description='回傳第幾頁結果',
        type=openapi.TYPE_NUMBER, default=1,
    ),
]
