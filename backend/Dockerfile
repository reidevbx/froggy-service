FROM python:3.12-slim

# python envs
ENV PYTHONFAULTHANDLER=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONHASHSEED=random \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100

# gettext: compilemessages 需要；libpq5: psycopg3 執行期依賴；curl: healthcheck 需要
RUN apt-get update \
    && apt-get install -y --no-install-recommends gettext libgettextpo-dev libpq5 curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .
