# ---------- Build frontend ----------
FROM node:20 AS frontend-build
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend ./

# Build the frontend with the API base path set to /api so requests
# can be proxied through Nginx in production.
ARG VITE_API_BASE=/api
ENV VITE_API_BASE=${VITE_API_BASE}
RUN npm run build

# ---------- Build backend ----------
FROM python:3.12-slim AS backend-build
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# ---------- Final image with Nginx ----------
FROM python:3.12-slim
WORKDIR /app

# install nginx and poppler-utils (for pdf2image)
RUN apt-get update && \
    apt-get install -y --no-install-recommends nginx poppler-utils && \
    rm -rf /var/lib/apt/lists/*

# copy python deps and source
COPY --from=backend-build /usr/local /usr/local
COPY --from=backend-build /app /app

# copy frontend build to nginx web root
COPY --from=frontend-build /frontend/dist /var/www/html

# add nginx config and startup script
COPY nginx.conf /etc/nginx/nginx.conf
COPY start.sh /start.sh
RUN chmod +x /start.sh

ENV API_ROOT_PATH=/api
EXPOSE 80
CMD ["/start.sh"]
