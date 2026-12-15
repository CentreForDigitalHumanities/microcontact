Demo data for testing
-------------------------------

To populate a local development instance with fictional speakers and playable audio:

```sh
python manage.py migrate
python manage.py seed_demo_data
```

The command only runs when the database has no `Place` or `Recording` records,
to ensure it is not run on a production database.

There are 12 public recordings and three private ones: open/pending, reviewed
but unpublished, and censored. Seven locations appear as map markers; Caxias do
Sul has only a private recording and should have no marker. Buenos Aires has
three public dialects to exercise the pie marker and grouped recording list.

Audio comes from `recordings/demo.wav` (a small file with a synthetic tone).

To start again from a clean slate in the container setup, remove the Compose
volumes (`podman compose down -v`) and seed again.

The integration tests exercise seeding, empty-database guard, real audio
conversion, API/media access, upload validation and admin publication:

```sh
podman compose exec app python -m pytest recordings/seed_demo_data_test.py
```

These tests use a temporary database and media directory.
