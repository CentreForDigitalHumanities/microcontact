Demo data for testing
-------------------------------

To populate a local instance with fictional speakers and playable audio:

```sh
python manage.py migrate
python manage.py seed_demo_data
```

The command is meant for local development on PostgreSQL (as in the Compose
setup) and only runs when the database has no `Place` or `Recording` records;
otherwise it is a no-op.

There are 12 public recordings and three private ones: open/pending, reviewed
but unpublished, and censored. Seven locations appear as map markers; Caxias do
Sul has only a private recording and should have no marker. Buenos Aires has
three public dialects to exercise the pie marker and grouped recording list.

Audio comes from `recordings/demo.wav` (a small file with a synthetic tone).

To start again from a clean slate in the container setup, remove the Compose
volumes (`podman compose down -v`) and seed again.

### Model and workflow

| Model | Role |
| --- | --- |
| `Country` | Localized names and a unique country code; owns places. |
| `Place` | Name, coordinates and external place ID; groups recordings on the map. |
| `Dialect` | Localized names and marker color; each recording has one dialect. |
| `Language` | Localized names; recordings can have multiple languages. |
| `AgeCategory` | Inclusive age range referenced by each demo speaker. |
| `Recording` | Speaker/uploader metadata, moderation flags, original audio and optional MP3 derivative. |

The public API lists reference data and places, and accepts recordings with a
nested place and at least one contact method (email or phone). It reuses places
by `placeID`. New uploads are open and private. Django admin handles review and
publication. The `public` flag alone controls inclusion in `/api/recordings/`
and the recordings nested in `/api/places/`; changing `status` alone does not
publish or withdraw a recording. One demo recording is deliberately open and
public to expose this distinction. Uploader contact fields are omitted from
public responses; a separate admin permission controls their visibility.

### Manual walkthrough

1. Build/start the frontend as described below, seed, and create an admin with
   `python manage.py createsuperuser` if needed. Seeding does not create users.
2. Open `/#contributions`, select Buenos Aires, inspect the three dialect groups
   and speaker details, and play a recording. The browser map and location
   search still require a working Google Maps key.
3. Open `/admin/recordings/recording/` and search for `Demo:`. Filter for private,
   open recordings to find `pending-toronto`. Set it to reviewed and public.
   Reload the contributions page to see the additional Toronto recording.
4. Use `/#participate` to choose a country/city and submit an audio file with
   speaker details and a contact method. An original WAV from a demo recording's
   admin page can serve as the upload file. The new upload should be open and
   private; publish it in admin, reload the map, and check playback.
5. Clear `public` in admin and reload to check that the contribution disappears.

The integration tests exercise seeding, empty-database guard, real audio
conversion, API/media access, upload validation and admin publication:

```sh
podman compose exec app python -m pytest recordings/seed_demo_data_test.py
```

These tests use a temporary database and media directory. They do not automate
the browser's Google Maps interactions. Public visibility here refers to API
listing/detail access; the existing media serving configuration does not enforce
recording visibility on a known file URL.
