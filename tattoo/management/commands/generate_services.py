from django.core.management.base import BaseCommand
from faker import Faker
from tattoo.models import Service, ServiceType
import random

class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker()
        types=list(ServiceType.objects.exclude(name="Неопределенно"))
        for _ in range(1000):
            Service.objects.create(
                name = fake.word(),
                price = fake.random_int(min=1000, max=500000),
                duration = fake.random_int(min=60, max=600),
                type=random.choice(types)
            )

            