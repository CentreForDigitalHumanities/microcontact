from django.db.models import Q

from .models import Recording


def can_access_media(user, path):
    if not path:
        return False
    # Both the original and the web copy use the same publication flag.
    recordings = Recording.objects.filter(Q(recording=path) | Q(recording_web=path))
    # Match Django admin's ModelAdmin.has_view_permission (view or change).
    if not (
        user.has_perm('recordings.view_recording')
        or user.has_perm('recordings.change_recording')
    ):
        recordings = recordings.filter(public=True)
    return recordings.exists()
