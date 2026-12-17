# Running Microcontact in containers

The Compose setup builds the frontend assets and runs Django's development server at <http://127.0.0.1:8000/>.

## Requirements and startup

Use rootless Podman with the Docker Compose provider, or Docker with Compose.

From the repository root:

```sh
cp .env.example .env
# Edit .env and set DJANGO_SECRET_KEY, GMAPIKEY and DJANGO_DB_PASSWORD.
podman compose up
podman compose logs -f app
```

For Docker, replace `podman compose` with `docker compose`.

To open a database shell:

```sh
podman compose exec db psql -U microcontact -d microcontact
```

The Python packages (`microcontact/` and `recordings/`) are bind-mounted into `/app`.
Compiled frontend assets are in the image alongside `/app/.tmp` and `/app/bower_components`.
Changes other than in the `microcontact`/`recordings` dirs need the image to be rebuilt:

```sh
podman compose up --build
```

To create an administrator in the running container:

```sh
podman compose exec app python manage.py createsuperuser
```

## Example data

Populate the running local instance with fictional profiles and playable synthetic audio:

```sh
podman compose exec app python manage.py seed_demo_data
```

This adds 15 recordings (12 public, three private) at eight locations, reusing
the migrated reference data, and converts copies of `recordings/demo.wav` into
`MEDIA_ROOT`. It only runs when the database has no `Place` or `Recording`
records; otherwise it is a no-op. For a clean slate, recreate the Compose
volumes with `podman compose down -v`.

## Podman vs Docker notes

When running a command that writes to the checkout, like generating migrations:

```sh
# Rootless Podman (container UID 0 maps to your host user):
podman compose exec --user 0 app python manage.py makemigrations

# Docker (match your host user if UID != 1000):
docker compose exec --user "$(id -u):$(id -g)" app python manage.py makemigrations
```

## Python tests

The test suite runs inside the app container against the PostgreSQL service.
pytest-django creates and removes a separate `test_<name>` database, so the
database role needs permission to create databases (the Compose role does):

```sh
podman compose exec app python -m pytest -q
```
