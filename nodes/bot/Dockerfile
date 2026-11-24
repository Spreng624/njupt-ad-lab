FROM python:3.12-slim
ARG HTTP_PROXY
ARG HTTPS_PROXY
ARG http_proxy
ARG https_proxy

RUN apt-get update && apt-get install -y --no-install-recommends \
      bash chromium chromium-driver iproute2 iputils-ping \
    && python3 -m pip install --no-cache-dir selenium==4.35.0 \
    && rm -rf /var/lib/apt/lists/*

ENTRYPOINT []
CMD ["/bin/bash"]
