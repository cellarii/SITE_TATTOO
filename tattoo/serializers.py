from rest_framework import serializers

from tattoo.models import Service, Portfolio, Review, Appointment, PortfolioImage, Profile, ServiceType
from django.contrib.auth.models import User

from datetime import datetime, timedelta
from django.utils import timezone

class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = '__all__'

class ServiceTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceType
        fields = '__all__'

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']

class PortfolioSerializer(serializers.ModelSerializer):
    service_instance=ServiceSerializer(source='service', read_only=True)
    master_instance=UserSerializer(source='master', read_only=True)
    class Meta:
        model = Portfolio
        fields = '__all__'

class PortfolioImageSerializer(serializers.ModelSerializer):
    protfolio_instance = PortfolioSerializer(source='portfolio', read_only=True)
    class Meta:
        model = PortfolioImage
        fields = '__all__'

def overlap(start, duration, exclude_id=None):
    end=start+timedelta(minutes=duration)
    appointments=Appointment.objects.filter(date=start.date()).exclude(id=exclude_id).select_related('service')

    result=[]
    for a in appointments:
        if(
            start<datetime.combine(a.date, a.time)+timedelta(minutes=a.service.duration)
            and end>datetime.combine(a.date, a.time)
        ): result.append(a)

    return result

def is_past(start):
    now = timezone.localtime().replace(second=0, microsecond=0, tzinfo=None)
    return start < now


class AppointmentSerializer(serializers.ModelSerializer):
    time = serializers.TimeField(format='%H:%M')
    service_instance=ServiceSerializer(source='service', read_only=True)
    master_instance=UserSerializer(source='master', read_only=True)
    client_instance=UserSerializer(source='client', read_only=True)

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        return super().create(validated_data)

    def validate(self, attrs):
        user=self.context['request'].user
        if not user.is_authenticated:
            raise serializers.ValidationError("Чтобы записаться, войдите в систему")

        start=datetime.combine(attrs['date'], attrs['time'])
        now=timezone.localtime().replace(second=0, microsecond=0, tzinfo=None)
        if is_past(start):
            raise serializers.ValidationError("Нельзя создать запись на прошедшее время")

        client=user

        if self.instance:
            client=attrs.get('client', self.instance.client)

        appointment_id=getattr(self.instance, 'id', None)
        busy_appointments=overlap(start, attrs['service'].duration, appointment_id)
        for appointment in busy_appointments:
            master_is_busy=attrs['master'].id==appointment.master_id
            client_is_busy=client.id==appointment.client_id
            if master_is_busy:
                raise serializers.ValidationError("Мастер в это время уже занят")
            elif client_is_busy:
                raise serializers.ValidationError("Клиент в это время уже занят")

        return attrs


    class Meta:
        model = Appointment
        fields = '__all__'
        extra_kwargs={'client': {'required': False}}

class ReviewSerializer(serializers.ModelSerializer):
    appointment_instance=AppointmentSerializer(source='appointment', read_only=True)

    def validate(self, attrs):
        user = self.context['request'].user
        if user.is_superuser:
            return attrs

        appointment = attrs['appointment']

        if appointment.client_id != user.id:
            raise serializers.ValidationError("Можно оставить отзыв только на свою запись")

        if not is_past(datetime.combine(appointment.date, appointment.time)):
            raise serializers.ValidationError("Отзыв можно оставить только на прошедшую запись")

        if Review.objects.filter(appointment=appointment).exists():
            raise serializers.ValidationError("Отзыв на эту запись уже оставлен")

        return attrs

    class Meta:
        model = Review
        fields = '__all__'

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = '__all__'