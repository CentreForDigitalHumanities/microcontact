"""Exercise demo data seeding with real signals, media files, and the public API."""

import io
import os
import subprocess
from importlib import import_module
from pathlib import Path

import pytest
from django.conf.urls.static import static
from django.core.files.base import ContentFile
from django.core.management import call_command

from .models import AgeCategory, Country, Dialect, Language, Place, Recording

PRIVATE_FIELDS = {'name', 'email', 'phone', 'relation_to_speaker', 'generation'}


def seed():
    output = io.StringIO()
    call_command('seed_demo_data', stdout=output)
    return output.getvalue()


@pytest.fixture
def media_urls(tmp_media_root, settings):
    # Recreate MEDIA_ROOT route for this test's temporary media directory.
    # Also ensure DEBUG=True to make static() add media routes.
    settings.DEBUG = True
    app_patterns = import_module(settings.ROOT_URLCONF).urlpatterns

    class MediaURLs:
        urlpatterns = static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) + app_patterns

    settings.ROOT_URLCONF = MediaURLs


@pytest.fixture
def existing_place(app_data):
    return Place.objects.create(
        placeID='existing-place',
        name='Toronto',
        country=Country.objects.get(code='CA'),
        latitude=43.6532,
        longitude=-79.3832,
    )


def media_snapshot(directory):
    # Snapshot media paths and mtimes to verify that seeding leaves existing files untouched.
    return {
        path: path.stat().st_mtime_ns
        for path in Path(directory).rglob('*')
        if path.is_file()
    }


def test_seed_creates_demo_recordings_and_playable_audio(app_data):
    counts_before = [model.objects.count() for model in (Country, Dialect, Language, AgeCategory)]

    assert 'Seeded 15 demo recordings across 8 places.' in seed()
    counts_after = [model.objects.count() for model in (Country, Dialect, Language, AgeCategory)]
    assert counts_after == counts_before
    assert Recording.objects.count() == 15
    assert Recording.objects.filter(public=True).count() == 12
    assert Place.objects.count() == 8

    # Decode a converted demo recording used for browser playback, without mocking ffmpeg.
    recording = Recording.objects.first()
    assert recording.recording_web.name.endswith('.mp3')
    # Read and decode the mp3 audio, discarding the output (null muxer, no output file)
    subprocess.check_call(['ffmpeg', '-v', 'error', '-i', recording.recording_web.path, '-f', 'null', '-'])


def test_public_api_and_media(app_data, media_urls, client):
    seed()
    public_ids = set(Recording.objects.filter(public=True).values_list('pk', flat=True))

    recordings = client.get('/api/recordings/', secure=True).json()
    assert {row['id'] for row in recordings} == public_ids
    for row in recordings:
        assert PRIVATE_FIELDS.isdisjoint(row)
        response = client.get(row['recording_web'], secure=True)
        assert response.status_code == 200
        # The test client's streaming iterator closes the response on exhaustion.
        # Closing it again can close PostgreSQL's enclosing test transaction.
        assert b''.join(response.streaming_content)

    places = client.get('/api/places/', secure=True).json()
    # Every public recording is in a place and every place recording is public.
    assert {r['id'] for place in places for r in place['recordings']} == public_ids
    # The demo data set has 7 places with recordings.
    assert sum(bool(place['recordings']) for place in places) == 7

    for private in Recording.objects.filter(public=False):
        assert client.get('/api/recordings/{}/'.format(private.pk), secure=True).status_code == 404


def test_seed_is_noop_when_recording_exists(existing_place, mp3_file, settings):
    recording = Recording.objects.create(
        name='Existing recording',
        dialect=Dialect.objects.first(),
        place=existing_place,
        recording=ContentFile(mp3_file.read(), name='existing.mp3'),
    )
    before = media_snapshot(settings.MEDIA_ROOT)
    assert before

    assert 'skipped' in seed()
    assert list(Recording.objects.values_list('pk', flat=True)) == [recording.pk]
    assert media_snapshot(settings.MEDIA_ROOT) == before
    recording.refresh_from_db()
    assert recording.name == 'Existing recording'
    assert Place.objects.count() == 1


def test_seed_is_noop_when_place_exists(existing_place, settings):
    assert 'skipped' in seed()
    assert Place.objects.count() == 1
    assert not Recording.objects.exists()
    assert not os.listdir(settings.MEDIA_ROOT)
