from rest_framework import serializers

from tattoo.models import Service, Portfolio, Review, Appointment, PortfolioImage, Profile, ServiceType
from django.contrib.auth.models import User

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

class AppointmentSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        if 'request' in self.context:
            validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

    time = serializers.TimeField(format='%H:%M')
    service_instance=ServiceSerializer(source='service', read_only=True)
    master_instance=UserSerializer(source='master', read_only=True)
    client_instance=UserSerializer(source='client', read_only=True)
    user_instance=UserSerializer(source='user', read_only=True)
    class Meta:
        model = Appointment
        fields = '__all__'

class ReviewSerializer(serializers.ModelSerializer):
    appointment_instance=AppointmentSerializer(source='appointment', read_only=True)
    class Meta:
        model = Review
        fields = '__all__'

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = '__all__'