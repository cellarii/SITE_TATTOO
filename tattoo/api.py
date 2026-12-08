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

from rest_framework import pagination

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
        qs = super().get_queryset().select_related('service', 'master', 'client', 'user')
        if self.request.user.is_superuser:
            return qs
            
        qs = qs.filter(user=self.request.user)
        return qs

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
                                                   'appointment__master',
                                                   'appointment__user')
    serializer_class=ReviewSerializer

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

    # me данные текущего пользователя
    # login для авторизации
    # logout