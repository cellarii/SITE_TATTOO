import datetime
import time

from django.http import HttpResponse, FileResponse
from docxtpl import DocxTemplate
from django.conf import settings
from openpyxl import  Workbook

from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from tattoo.models import Profile, Service, Appointment, Review, Portfolio, PortfolioImage, ServiceType
from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate

from tattoo.serializers import ServiceSerializer, PortfolioSerializer, ReviewSerializer, AppointmentSerializer
from tattoo.serializers import UserSerializer, PortfolioImageSerializer, ServiceTypeSerializer
from tattoo.serializers import ProfileSerializer

from django.db.models import Avg, Max, Min, Count, Sum, Q
from django.utils import timezone
from rest_framework import serializers

import pyotp

from rest_framework.permissions import IsAuthenticated
from tattoo.serializers import overlap, is_past

from tattoo.permissions import TotpRequired, IsSuperuserOrReadOnly, IsClientCreateOrReadOnly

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
    permission_classes=[IsSuperuserOrReadOnly]

    filter_params={
        'type': 'type_id',
    }
    
    def get_queryset(self):
        qs =super().get_queryset()
        for param, field in self.filter_params.items():
            value=self.request.query_params.get(param)
    
            if not value or value=='all':
                continue
            qs = qs.filter(**{field: value})
    
        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg_price = serializers.FloatField()
        min_price = serializers.IntegerField()
        max_price = serializers.IntegerField()
        avg_duration = serializers.FloatField()

    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg_price=Avg("price"),
            min_price=Min("price"),
            max_price=Max("price"),
            avg_duration=Avg("duration"),
        )
        return Response(self.StatsSerializer(instance=stats).data)

class ServiceTypeViewSet(
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    GenericViewSet
    ):
    queryset = ServiceType.objects.all()
    serializer_class = ServiceTypeSerializer
    permission_classes=[IsSuperuserOrReadOnly]

    class StatsSerializer(serializers.Serializer):
        count=serializers.IntegerField()
        avg=serializers.FloatField()
        max=serializers.IntegerField()
        min=serializers.IntegerField()

    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = ServiceType.objects.aggregate(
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
    permission_classes=[IsSuperuserOrReadOnly]

    filter_params={
            'master': 'master_id',
            'service': 'service_id',
        }
        
    def get_queryset(self):
        qs =super().get_queryset()
        for param, field in self.filter_params.items():
            value=self.request.query_params.get(param)
        
            if not value or value=='all':
                continue
            qs = qs.filter(**{field: value})
        
        return qs

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        masters = serializers.IntegerField()
        services = serializers.IntegerField()
        images = serializers.IntegerField()

    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("id", distinct=True),
            masters=Count("master", distinct=True),
            services=Count("service", distinct=True),
            images=Count("images"),
        )
        return Response(self.StatsSerializer(instance=stats).data)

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
    permission_classes=[IsSuperuserOrReadOnly]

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

    filter_params={
            'service': 'service',
            'master': 'master',
            'year': 'date__year',
    }

    def get_queryset(self):
        qs = super().get_queryset().select_related('service', 'master', 'client')

        user = self.request.user

        if user.is_superuser:
            pass
        elif user.profile.role == Profile.Role.client:
            qs = qs.filter(client=user)
        elif user.profile.role == Profile.Role.master:
            qs = qs.filter(master=user)
        else:
            return qs.none()

        for param, field in self.filter_params.items():
            value = self.request.query_params.get(param)

            if not value or value == 'all':
                continue

            if param in ('service', 'master'):
                qs = qs.filter(**{field: value})

            elif param == 'year':
                if value.isdigit():
                    qs = qs.filter(**{field: int(value)})

        return qs

        
    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        soon = serializers.IntegerField()
        total_price = serializers.IntegerField()
        avg_price = serializers.FloatField()

    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            soon=Count("id", filter=Q(date__gte=timezone.localdate())),
            total_price=Sum("service__price"),
            avg_price=Avg("service__price"),
        )
        return Response(self.StatsSerializer(instance=stats).data)

    @action(methods=['GET'], detail=False, url_path='generate-word')
    def generate_word(self, request, *args, **kwargs):
        path=settings.BASE_DIR / 'templates' / 'tattoo' / 'Sample.docx'
        doc=DocxTemplate(path)

        appointments=self.get_queryset().select_related('service', 'master', 'client')

        name='Мои записи'
        context={
            "items":[
                {
                    "date": f"{a.date} {a.time}",
                    "master": a.master.username,
                    "client": a.client.username,
                    "service": a.service.name,
                    "comment": a.comment
                }
                for a in appointments
            ]
        }

        doc.render(context)

        import io
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)

        response =  FileResponse(
            buffer,
            as_attachment=True,
            filename=f"{name}.docx"
        )
        return response

    class SlotSerializer(serializers.Serializer):
        service=serializers.PrimaryKeyRelatedField(queryset=Service.objects.all())
        date=serializers.DateField()
        time=serializers.TimeField()

    @action(detail=False, methods=['GET'], url_path='free-masters', permission_classes=[IsAuthenticated])
    def free_masters(self, request):
        slot=self.SlotSerializer(data=request.query_params)
        slot.is_valid(raise_exception=True)
        data=slot.validated_data

        start=datetime.datetime.combine(data['date'], data['time'])
        if is_past(start):
            raise serializers.ValidationError("Нельзя записаться на прошедшее время")

        busy_appointments=overlap(start, data['service'].duration)
        for appointment in busy_appointments:
            if request.user.id==appointment.client.id:
                raise serializers.ValidationError("У вас уже есть запись на это время")

        masters=User.objects.filter(profile__role=Profile.Role.master)
        busy_masters=[]

        for appointment in busy_appointments:
            busy_masters.append(appointment.master.id)

        masters=masters.exclude(id__in=busy_masters)

        masters=masters.order_by('username')

        return Response(UserSerializer(masters, many=True).data)

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), TotpRequired()]

        return super().get_permissions()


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
    permission_classes=[IsClientCreateOrReadOnly]
    def get_permissions(self):
        if self.action == 'create':
            return [IsClientCreateOrReadOnly(), TotpRequired()]

        return super().get_permissions()

    filter_params={
        'rating': 'rating',
        'year': 'appointment__date__year',
    }

    def get_queryset(self):
        qs =super().get_queryset()
        for param, field in self.filter_params.items():
            value=self.request.query_params.get(param)

            if value=='all' or not value:
                 continue

            if param=='rating':
                if value=='good':
                    qs=qs.filter(**{f'{field}__gte':4})
                 
                if value=='bad':
                    qs=qs.filter(**{f'{field}__lte':3})

            if param=='year':
                qs=qs.filter(**{field:int(value)})

        return qs
        

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg_rating = serializers.FloatField()
        good = serializers.IntegerField()
        bad = serializers.IntegerField()

    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            count=Count("*"),
            avg_rating=Avg("rating"),
            good=Count("id", filter=Q(rating__gte=4)),
            bad=Count("id", filter=Q(rating__lte=3)),
        )
        return Response(self.StatsSerializer(instance=stats).data)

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

    @action(detail=False, url_path='refresh-totp', methods=['POST'])
    def refresh_totp(self, request, *args, **kwargs):
        random_str = pyotp.random_base32()
        k = pyotp.totp.TOTP(random_str)
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()

        url=k.provisioning_uri(name=self.request.user.username, issuer_name='Тату-студия')
        return Response({
            "url": url
        })

    # @action(detail=False, url_path='validate-totp', methods=['POST'])
    # def validate_totp(self, request, *args, **kwargs):
    #     class InnerSerializer(serializers.Serializer):
    #         key=serializers.CharField()

    #     serializer=InnerSerializer(data=self.request.data)
    #     serializer.is_valid()

    #     k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

    #     if k.verify(serializer.validated_data['key']):
    #         request.session['totp_activated']=True
    #         request.session['totp_timeout']=datetime.datetime.now()+datetime.timedelta(seconds=30)
    #         return Response({'status': 'ok'})

    #     request.session['totp_activated']=False
    #     return Response({'status': 'resticted'})

    @action(detail=False, url_path="validate-totp", methods=["POST"], permission_classes=[IsAuthenticated])
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()
        serializer = InnerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.profile.totp_key:
            return Response(status=403)
        k = pyotp.totp.TOTP(request.user.profile.totp_key)
        if k.verify(serializer.validated_data['key'], valid_window=0):
            request.session["totp_activated"] = True
            request.session['totp_timeout'] = int(time.time()) + 10
            return Response({'status': 'ok'})
        request.session["totp_activated"] = False
        return Response({'status': 'restricted'})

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
        totp_activated = (
            request.session.get('totp_activated', False)
            and int(time.time()) < request.session.get('totp_timeout', 0)
        )

        if self.request.user.is_authenticated:
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "role": self.request.user.profile.role,
                "is_superuser": self.request.user.is_superuser,
                'totp_activated': totp_activated,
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