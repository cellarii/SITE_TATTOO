from django.core.management.base import BaseCommand
from faker import Faker
from tattoo.models import Profile
from django.contrib.auth.models import User

from transliterate import translit
import re
from tqdm import tqdm

class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker(['ru_RU'])
        for _ in tqdm(list(range(500))):
            fio = fake.name()
            fio_translited = translit(fio, 'ru', reversed=True).lower()
            fio_translited = re.sub("['-]", "", fio_translited)
            fio_translited = fio_translited.replace(" ", "_")

            username = f"client_{fio_translited}"

            user = User.objects.create_user(
                username=username,
                email=f"{username}@gmail.com",
                password="123"
            )
            user.profile.role = Profile.Role.client
            user.profile.save()