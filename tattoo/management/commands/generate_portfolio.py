from django.core.management.base import BaseCommand
from faker import Faker
from tattoo.models import Service, Portfolio
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    def handle(self, *args, **options):
        services = list(Service.objects.all())
        masters = list(User.objects.filter(profile__role='master'))
        for _ in range(20):
            Portfolio.objects.create(
                master = random.choice(masters),
                Service=random.choice(services)
            )