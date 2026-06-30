from django.core.cache import cache
from django.core.management.base import BaseCommand

from apps.cases import insights


class Command(BaseCommand):

    def handle(self, **options):
        for data_func_name in insights.__all__:
            func = getattr(insights, data_func_name)
            # timeout=None：永久快取（沿用原 Redis 無 TTL 行為），由本 command 重算覆蓋。
            cache.set(func.__name__, func(), None)

        print('Insights data successfully cached!')
