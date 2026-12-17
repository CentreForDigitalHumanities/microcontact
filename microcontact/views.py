import requests

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.core.files.storage import default_storage
from django.http import FileResponse, Http404, HttpResponse
from django.views.decorators.http import require_safe


@require_safe
def serve_media(request, path, can_access):
    # Check access first so a denial doesn't reveal whether the file exists.
    if not can_access(request.user, path):
        raise PermissionDenied

    try:
        file = default_storage.open(path, 'rb')
    except FileNotFoundError as exc:
        raise Http404 from exc
    return FileResponse(file)


def proxy_maps(request):
    url = 'https://maps.google.com/maps/api/js'
    payload = {'v': 3, 'libraries': 'places', 'key': settings.GMAPIKEY}
    response = requests.get(url, params=payload)
    return HttpResponse(response, content_type='application/x-javascript')
