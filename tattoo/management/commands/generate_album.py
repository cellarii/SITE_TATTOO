from django.core.management.base import BaseCommand
from faker import Faker
from tattoo.models import Portfolio, PortfolioImage
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    def handle(self, *args, **options):
        fake=Faker()
        portfolios=list(Portfolio.objects.all())
        for _ in range(20):
            PortfolioImage.objects.create(
                portfolio=random.choice(portfolios),
                image=None
            )