from django.core.management.base import BaseCommand
from faker import Faker
from tattoo.models import Appointment, Review
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker(['ru_RU'])

        appointments = list(Appointment.objects.all())
        for _ in range(20):
            Review.objects.create(
                appointment = random.choice(appointments),
                comment = fake.sentence(),
                rating = fake.random_int(min=1, max=5)
            )