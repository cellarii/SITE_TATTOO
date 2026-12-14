from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

# Create your models here.
class Profile(models.Model):
    class Role(models.TextChoices):
        undefined = 'undefined', 'Неопределенный'
        client = 'client', 'Клиент'
        master = 'master', 'Мастер'

    class Meta:
         verbose_name="Профиль"
         verbose_name_plural="Профили"

    user=models.OneToOneField("auth.User", on_delete=models.CASCADE)
    role = models.TextField("Роль", choices=Role, default=Role.undefined)
    totp_key = models.TextField("TOTP", null=True, blank=True)

    def __str__(self):
         return self.user.username

@receiver(post_save, sender=User)
def on_user_create(sender, instance, created, *args, **kwargs):
     if created:
          Profile.objects.create(user=instance)
        
class Service(models.Model):
    name = models.TextField("Название")
    price = models.IntegerField("Стоимость")
    duration = models.PositiveBigIntegerField("Длительность (мин)", null=False)
    type=models.ForeignKey("tattoo.ServiceType", null=True, on_delete=models.SET_DEFAULT, default=4, blank=True)
    image = models.ImageField("Картинка", null = True, upload_to="service")

    class Meta:
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"

    def __str__(self):
         return self.name

class ServiceType(models.Model):
    name = models.TextField("Название")

    class Meta:
        verbose_name = "Вид услуги"
        verbose_name_plural = "Вид услуги"

    def __str__(self):
         return self.name

class Portfolio(models.Model):
    service = models.ForeignKey("tattoo.Service", on_delete=models.SET_NULL, null=True)
    master = models.ForeignKey("auth.User", on_delete=models.SET_NULL, null=True)

    class Meta:
            constraints=[models.UniqueConstraint(fields=['service', 'master'], name='unique_portfolio')]
            verbose_name = "Портфолио"
            verbose_name_plural = "Портфолио"

    def __str__(self):
          return f'{self.master.username} {self.service.name}'
    

class PortfolioImage(models.Model):
      portfolio = models.ForeignKey("tattoo.Portfolio", on_delete=models.CASCADE, null = True, blank = True, related_name="images")
      image = models.ImageField("Картинка", null = True, upload_to="portfolio_image")

      class Meta:
            verbose_name = "Фото альбома"
            verbose_name_plural = "Фото альбома"

class Appointment(models.Model):
    class Status(models.TextChoices):
          confirmed = 'confirmed', 'Подтверждено'
          cancelled = 'cancelled', 'Отменено'
          completed = 'completed', 'Завершено'
    
    date = models.DateField("Дата")
    time = models.TimeField("Время")
    service = models.ForeignKey("tattoo.Service", on_delete=models.CASCADE)
    master = models.ForeignKey("auth.User", on_delete=models.CASCADE, related_name="master_appointment")
    client = models.ForeignKey("auth.User", on_delete=models.CASCADE, related_name="client_appointment")
    comment = models.TextField("Комментарий", blank = True)

    class Meta:
                verbose_name = "Запись"
                verbose_name_plural = "Записи"

    def __str__(self):
         return f'{self.date} {self.time} {self.service}'

class Review(models.Model):
    class Rating(models.IntegerChoices):
           one = 1
           two = 2
           three = 3
           four = 4
           five = 5

    appointment = models.ForeignKey("tattoo.Appointment", on_delete=models.CASCADE)
    rating = models.IntegerField("Оценка", choices = Rating, null=True)
    comment = models.TextField("Комментарий", null=True)
    class Meta:
                 verbose_name = "Отзыв"
                 verbose_name_plural = "Отзывы"  