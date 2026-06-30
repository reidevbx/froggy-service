#!/usr/bin/env bash

set -o errexit
set -o pipefail
set -o nounset

# 啟動時做「不碰 DB、冪等」的準備：收集 static（whitenoise manifest）、編譯翻譯。
# 兩者不需資料庫/外部服務，每實例各做一次即可（Cloud Run 容器 FS 可寫）。
python manage.py collectstatic --noinput --verbosity 0
python manage.py compilemessages

# migrate / createcachetable 碰 DB、只需一次，改在部署步驟執行（見 DEPLOY.md），
# 避免多實例併發 migrate。
# serve：吃 Cloud Run 注入的 $PORT，本機 fallback 8000。
# 用 gthread worker（zero 額外相依、無 gevent monkey-patch 與 psycopg3 的衝突風險，
# 對外部 I/O—firebase / sendgrid / GCS—以執行緒提供併發）。
gunicorn config.wsgi -w 3 --worker-class gthread --threads 4 -t 120 -b "0.0.0.0:${PORT:-8000}" --chdir=/app
