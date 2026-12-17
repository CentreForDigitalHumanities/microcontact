from pathlib import Path

import pytest
from django.contrib.auth.models import Permission
from django.core.files import File
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage

from .models import Recording


@pytest.fixture
def recording(dialects_in_db, places_in_db, amr_file):
    return Recording.objects.create(
        dialect=dialects_in_db[0],
        place=places_in_db[0],
        recording=File(amr_file, name='speech.amr'),
    )


def assert_serves_file(client, file):
    response = client.get(file.url, secure=True)
    assert response.status_code == 200
    assert response.getvalue() == Path(file.path).read_bytes()


def test_publication_controls_media_access(client, recording):
    files = (recording.recording, recording.recording_web)
    for file in files:
        assert client.get(file.url, secure=True).status_code == 403

    recording.public = True
    recording.save(update_fields=['public'])
    for file in files:
        assert_serves_file(client, file)


@pytest.mark.parametrize('codename', ['view_recording', 'change_recording'])
def test_private_media_requires_recording_permission(client, django_user_model, recording, codename):
    files = (recording.recording, recording.recording_web)
    user = django_user_model.objects.create_user(username='reviewer')
    client.force_login(user)
    for file in files:
        assert client.get(file.url, secure=True).status_code == 403

    user.user_permissions.add(Permission.objects.get(
        content_type__app_label='recordings', codename=codename,
    ))
    for file in files:
        assert_serves_file(client, file)


def test_unregistered_file_is_denied(app_data, client, admin_client):
    name = default_storage.save('other/notes.txt', ContentFile(b'private'))
    url = default_storage.url(name)
    assert client.get(url, secure=True).status_code == 403
    assert admin_client.get(url, secure=True).status_code == 403


def test_missing_file_returns_403_unauthorized_and_404_authorized(client, admin_client, recording):
    Path(recording.recording.path).unlink()
    url = recording.recording.url
    assert client.get(url, secure=True).status_code == 403
    assert admin_client.get(url, secure=True).status_code == 404
