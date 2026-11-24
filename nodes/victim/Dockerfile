FROM alpine:3.20 AS detector-build
ARG APK_MIRROR=https://dl-cdn.alpinelinux.org/alpine
ARG HTTP_PROXY
ARG HTTPS_PROXY
ARG http_proxy
ARG https_proxy
RUN sed -i "s|https://dl-cdn.alpinelinux.org/alpine|${APK_MIRROR}|g" /etc/apk/repositories \
    && apk add --no-cache gcc musl-dev libpcap-dev
COPY sniff-detector.c /src/sniff-detector.c
RUN gcc -O2 -Wall -Wextra -static -o /sniff-detector /src/sniff-detector.c -lpcap

FROM njupt-ad-lab/bot:v1
ARG HTTP_PROXY
ARG HTTPS_PROXY
ARG http_proxy
ARG https_proxy
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
      bash ca-certificates curl iproute2 iptables iputils-ping \
      openssh-client openssh-server xauth xvfb x11vnc \
      novnc websockify openbox fonts-dejavu-core fonts-noto-cjk \
      tcpdump libpcap0.8 procps \
    && rm -rf /var/lib/apt/lists/*

COPY --from=detector-build /sniff-detector /usr/local/bin/sniff-detector
RUN echo 'root:lab' | chpasswd

EXPOSE 22 6080
CMD ["/bin/bash"]
