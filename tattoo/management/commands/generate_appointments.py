from django.core.management.base import BaseCommand
from faker import Faker
from tattoo.models import Appointment, Service
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker(['ru_RU'])

        services = list(Service.objects.all())
        masters = list(User.objects.filter(profile__role='master'))
        clients = list(User.objects.filter(profile__role='client'))
        for _ in range(20):
            client = random.choice(clients)
            Appointment.objects.create(
                date = fake.date(),
                time = fake.time(),
                comment = fake.sentence(),
                service = random.choice(services),
                master = random.choice(masters),
                client = client,
                user = client
            )