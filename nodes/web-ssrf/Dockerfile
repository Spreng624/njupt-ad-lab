FROM php:8.3-apache
ARG HTTP_PROXY
ARG HTTPS_PROXY
ARG http_proxy
ARG https_proxy

RUN apt-get -o Acquire::Retries=5 update \
    && apt-get -o Acquire::Retries=5 install -y --no-install-recommends python3 iproute2 \
    && docker-php-ext-install pdo pdo_mysql \
    && rm -rf /var/lib/apt/lists/* \
    && a2enmod rewrite

COPY app/ /var/www/html/
COPY internal_metadata.py /opt/internal_metadata.py
RUN mkdir -p /var/www/html/uploads && chown -R www-data:www-data /var/www/html/uploads \
    && printf 'session.cookie_httponly=0\nsession.cookie_samesite=Lax\ndisplay_errors=On\n' \
       >/usr/local/etc/php/conf.d/lab.ini

ENTRYPOINT []
CMD ["/bin/bash"]
