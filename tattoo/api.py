from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from tattoo.models import Profile, Service, Appointment, Review, Portfolio, PortfolioImage
from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate

from tattoo.serializers import ServiceSerializer, PortfolioSerializer, ReviewSerializer, AppointmentSerializer
from tattoo.serializers import UserSerializer, PortfolioImageSerializer
from tattoo.serializers import ProfileSerializer

from django.db.models import Avg, Max, Min, Count
from rest_framework import serializers

class ServiceViewSet(
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    GenericViewSet
    ):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer

    class StatsSerializer(serializers.Serializer):
        count=serializers.IntegerField()
        avg=serializers.FloatField()
        max=serializers.IntegerField()
        min=serializers.IntegerField()

    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = Service.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class PortfolioViewSet(
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    GenericViewSet
    ):
    queryset = Portfolio.objects.all()
    serializer_class=PortfolioSerializer

    class StatsSerializer(serializers.Serializer):
        count=serializers.IntegerField()
        avg=serializers.FloatField()
        max=serializers.IntegerField()
        min=serializers.IntegerField()
    
    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = Portfolio.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class PortfolioImageViewSet(
    mixins.ListModelMixin,
        mixins.DestroyModelMixin,
        mixins.CreateModelMixin,
        mixins.RetrieveModelMixin,
        mixins.UpdateModelMixin,
        GenericViewSet
):
    queryset = PortfolioImage.objects.all()
    serializer_class=PortfolioImageSerializer

    class StatsSerializer(serializers.Serializer):
            count=serializers.IntegerField()
            avg=serializers.FloatField()
            max=serializers.IntegerField()
            min=serializers.IntegerField()
        
    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = PortfolioImage.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class AppointmentViewSet(
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    GenericViewSet
    ):
    queryset = Appointment.objects.all()
    serializer_class=AppointmentSerializer

    def get_queryset(self):
        qs = super().get_queryset().select_related('service', 'master', 'client')

        user=self.request.user

        if user.is_superuser:
            return qs

        role=user.profile.role

        if role==Profile.Role.client:
            return qs.filter(client=user)

        if role==Profile.Role.master:
            return qs.filter(master=user)

        return qs.none()
        
    class StatsSerializer(serializers.Serializer):
            count=serializers.IntegerField()
            avg=serializers.FloatField()
            max=serializers.IntegerField()
            min=serializers.IntegerField()
        
    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = Appointment.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class ReviewViewSet(
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    GenericViewSet
    ):
    queryset = Review.objects.all().select_related('appointment',
                                                   'appointment__service',
                                                   'appointment__client',
                                                   'appointment__master')
    serializer_class=ReviewSerializer

    class StatsSerializer(serializers.Serializer):
            count=serializers.IntegerField()
            avg=serializers.FloatField()
            max=serializers.IntegerField()
            min=serializers.IntegerField()
        
    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = Review.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class UserViewSet(
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    GenericViewSet
    ):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    class StatsSerializer(serializers.Serializer):
            count=serializers.IntegerField()
            avg=serializers.FloatField()
            max=serializers.IntegerField()
            min=serializers.IntegerField()
        
    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = User.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class ProfileViewSet(mixins.ListModelMixin, GenericViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer

    @action(detail=False, url_path='masters', methods=['GET'])
    def get_masters(self, *args, **kwargs):
        masters = User.objects.filter(profile__role=Profile.Role.master)

        serializer = UserSerializer(masters, many=True)
        return Response(serializer.data)


    @action(detail=False, url_path='clients', methods=['GET'])
    def get_clients(self, *args, **kwargs):
        clients = User.objects.filter(profile__role=Profile.Role.client)

        serializer = UserSerializer(clients, many=True)
        return Response(serializer.data)

    @action(detail=False, url_path='me', methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        data = {
            'is_authenticated':self.request.user.is_authenticated
        }

        if self.request.user.is_authenticated:
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "role": self.request.user.profile.role
            })


        return Response(data = data)

    @action(detail=False, url_path='logout', methods=['POST'])
    def logout(self, *args, **kwargs):
        django_logout(self.request)

        return Response()

    @action(detail=False, url_path="login", methods=['POST'])
    def login(self, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']

        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success= True
            status_code = 200
            django_login(self.request, user)

        return Response({
            'success': success
        }, status = status_code)

    class StatsSerializer(serializers.Serializer):
            count=serializers.IntegerField()
            avg=serializers.FloatField()
            max=serializers.IntegerField()
            min=serializers.IntegerField()
        
    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = Profile.objects.aggregate(
            count=Count("*"),
            avg=Avg("id"),
            max=Max("id"),
            min=Min("id"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)