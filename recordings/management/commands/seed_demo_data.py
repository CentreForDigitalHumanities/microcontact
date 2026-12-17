"""Seed local development demo data through the normal recording save signals."""

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from recordings.demo_data import AUDIO_PATH, PLACES, PLACE_PREFIX, PROFILES, source_label
from recordings.models import AgeCategory, Country, Dialect, Language, Place, Recording


class Command(BaseCommand):
    help = 'Seed fictional speakers, map locations and sample audio into an empty local database.'
    requires_migrations_checks = True

    def handle(self, *args, **options):
        if Recording.objects.exists() or Place.objects.exists():
            self.stdout.write(
                'Demo data skipped: database already contains places or recordings.'
            )
            return

        countries = {c.code: c for c in Country.objects.all()}
        dialects = {d.it: d for d in Dialect.objects.all()}
        languages = {l.it: l for l in Language.objects.all()}
        ages = {(a.least, a.greatest): a for a in AgeCategory.objects.all()}

        with open(AUDIO_PATH, 'rb') as audio:
            wav_bytes = audio.read()

        with transaction.atomic():
            places = {
                place['slug']: Place.objects.create(
                    placeID=PLACE_PREFIX + place['slug'],
                    name=place['name'],
                    country=countries[place['country']],
                    latitude=place['latitude'],
                    longitude=place['longitude'],
                )
                for place in PLACES
            }

            for profile in PROFILES:
                slug = profile['slug']
                recording = Recording(
                    name='Demo: ' + profile['name'],
                    email=slug + '@example.invalid',
                    place=places[profile['place']],
                    dialect=dialects[profile['dialect']],
                    age=ages[profile['age']],
                    sex=profile['sex'],
                    education=profile['education'],
                    generation=profile['generation'],
                    origin=profile.get('origin', ''),
                    migrated=profile.get('migrated'),
                    relation_to_speaker=profile.get('relation_to_speaker', ''),
                    status=profile.get('status', Recording.REVIEWED),
                    public=profile.get('public', True),
                    recording_original_datasource=source_label(profile),
                    recording=ContentFile(
                        wav_bytes, name='demo/{}.wav'.format(slug),
                    ),
                )
                recording.full_clean()
                recording.save()
                recording.languages.set(
                    [languages[name] for name in profile['languages']]
                )

        self.stdout.write(self.style.SUCCESS(
            'Seeded {} demo recordings across {} places.'.format(
                Recording.objects.count(), Place.objects.count(),
            )
        ))
