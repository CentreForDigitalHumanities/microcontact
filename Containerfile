# Microcontact development container image (rootless Podman / Docker Compose).
#
# Uses a two-stage build to facilitate compiling the Grunt/CoffeeScript/Sass
# frontend. With node-sass 4.14 this requires Node 12.
FROM docker.io/library/node:12-bullseye AS assets

WORKDIR /src

COPY package.json package-lock.json bower.json ./
RUN npm ci --no-audit --no-fund \
    && npm install --global bower@1.8.14 \
    && bower install --allow-root --config.interactive=false --config.analytics=false

COPY Gruntfile.coffee ./
COPY grunt-tasks ./grunt-tasks
COPY client ./client
RUN ./node_modules/.bin/grunt compile

FROM docker.io/library/python:3.7-slim

# Keep Python bytecode and pytest cache out of /app so the container does not
# write into bind-mounted source directories. This lets non-root USER app work
# on both rootless Podman and Docker without UID-mapping overrides.
ENV DEBIAN_FRONTEND=noninteractive \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    DJANGO_SETTINGS_MODULE=microcontact.settings_container \
    DJANGO_MEDIA_ROOT=/app/media \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTEST_ADDOPTS="-o cache_dir=/tmp/pytest_cache"

# Build and runtime dependencies for python-ldap/pyldap, psycopg2,
# python-magic, and ffmpeg (AMR/WAV -> MP3 conversion in recordings/convert_audio.py).
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        gcc libc6-dev libldap2-dev libsasl2-dev libpq-dev libffi-dev \
        libmagic1 ffmpeg \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --create-home app

WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

# Grunt compile creates relative symlinks inside .tmp pointing back to
# bower_components/ and client/, so keep those targets.
COPY --from=assets /src/bower_components ./bower_components
COPY --from=assets /src/.tmp ./.tmp
COPY client/image ./client/image
COPY client/script/mock ./client/script/mock

COPY manage.py conftest.py ./
COPY microcontact ./microcontact
COPY recordings ./recordings
COPY container/entrypoint.sh /usr/local/bin/entrypoint.sh

RUN chmod +x /usr/local/bin/entrypoint.sh \
    && mkdir -p /app/media \
    && chown app:app /app/media

USER app

EXPOSE 8000

# Preserve Django's KeyboardInterrupt exit path when stopping PID 1.
STOPSIGNAL SIGINT

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
