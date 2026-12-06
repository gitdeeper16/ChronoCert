# ChronoCert — Measuring quantum exposure of live TLS certificate chains
FROM python:3.11-slim

LABEL maintainer="Samir Baladi <gitdeeper@gmail.com>"
LABEL description="ChronoCert — Measuring quantum exposure of live TLS certificate chains"
LABEL version="0.1.0"
LABEL org.opencontainers.image.source="https://github.com/gitdeeper16/ChronoCert"
LABEL org.opencontainers.image.licenses="MIT"

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .
RUN pip install -e .

RUN useradd -m -u 1000 chronocert && chown -R chronocert:chronocert /app
USER chronocert

ENV PYTHONUNBUFFERED=1

ENTRYPOINT ["chronocert"]
CMD ["--help"]
