# 前端正式環境 image：Vite build 出靜態檔，由 nginx 提供。
# 開發環境另用 docker-compose 的 node:20-alpine 跑 vite dev server（HMR）。

# --- build stage ---
FROM node:20-alpine AS build
WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm ci || npm install

COPY . .
# 建置期變數可於 build 時以 --build-arg 帶入
ARG VITE_ASSET_BASE
ARG VITE_SENTRY_PUBLIC_DSN
ARG VITE_GOOGLE_ANALYTICS
RUN npm run build

# --- serve stage ---
FROM nginx:alpine AS serve
# Vite 預設輸出至 dist/
COPY --from=build /app/dist /usr/share/nginx/html
# SPA 路由 fallback
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
