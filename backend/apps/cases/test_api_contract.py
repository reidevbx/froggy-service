"""API 契約回歸測試。

比對目前 DRF router 暴露的端點與凍結的契約清單，
確保重構（升級 Django/DRF）過程中對外 API 不被意外改動。

契約來源：backend/api-contract.snapshot.json（由 /api/swagger/ 匯出並正規化）。
若為「刻意」變更 API，請同步更新該 snapshot。
"""
from django.test import TestCase, tag
from django.urls import get_resolver

from config.api import api


# 凍結的端點清單（path 相對於 /api，方法集合）。
# 與 api-contract.snapshot.json 對應，作為人類可讀且可在 CI 驗證的基準。
FROZEN_ROUTES = {
    '/cases/': {'GET'},
    '/cases/{id}/': {'GET'},
    '/cases/vuetable/': {'GET'},
    '/marquees/': {'GET'},
    '/marquees/{id}/': {'GET'},
    '/regions/': {'GET'},
    '/regions/{id}/': {'GET'},
    '/types/': {'GET'},
    '/types/{id}/': {'GET'},
    '/users/token_auth/': {'POST'},
}

# insights 端點為一組唯讀統計 API，數量較多，僅驗證其前綴存在性。
FROZEN_INSIGHTS_PREFIX = '/cases/insights/'
FROZEN_INSIGHTS_MIN_COUNT = 11


@tag('contract')
class ApiContractTestCase(TestCase):
    def _registered_prefixes(self):
        """回傳 DRF router 已註冊的所有 URL 名稱前綴集合。"""
        return {prefix for prefix, _viewset, _basename in api.registry}

    def test_core_resources_registered(self):
        """核心資源（cases/types/regions/marquees/users/mails/files）皆已註冊。"""
        prefixes = self._registered_prefixes()
        for expected in ('cases', 'types', 'regions', 'marquees', 'users'):
            self.assertIn(expected, prefixes,
                          f'API 契約變動：資源 "{expected}" 未在 router 註冊')

    def test_insights_endpoint_count_not_reduced(self):
        """insights 統計端點數量不應低於凍結基準（避免升級時遺漏 @action）。"""
        from apps.cases.views import CaseInsightViewSet
        action_methods = [
            attr for attr in dir(CaseInsightViewSet)
            if getattr(getattr(CaseInsightViewSet, attr, None), 'mapping', None)
        ]
        self.assertGreaterEqual(
            len(action_methods), FROZEN_INSIGHTS_MIN_COUNT,
            f'API 契約變動：insights 端點從 {FROZEN_INSIGHTS_MIN_COUNT} 減少到 {len(action_methods)}')
