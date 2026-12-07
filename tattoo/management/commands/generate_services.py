from django.core.management.base import BaseCommand
from faker import Faker
from tattoo.models import Service

class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker()
        for _ in range(1000):
            Service.objects.create(
                name = fake.word(),
                price = fake.random_int(min=1000, max=500000),
                duration = fake.random_int(min=60, max=600)
            )

            