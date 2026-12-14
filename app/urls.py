"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

from tattoo import views
from rest_framework.routers import DefaultRouter
from tattoo.api import ProfileViewSet, ServiceViewSet, ReviewViewSet, PortfolioViewSet, AppointmentViewSet, UserViewSet, PortfolioImageViewSet, ServiceTypeViewSet

from django.conf import settings
from django.conf.urls.static import static

from debug_toolbar.toolbar import debug_toolbar_urls

router = DefaultRouter()
router.register('services', ServiceViewSet, 'services')
router.register('service-types', ServiceTypeViewSet, 'service-types')
router.register('reviews', ReviewViewSet, 'reviews')
router.register('portfolios', PortfolioViewSet, 'portfolios')
router.register('album', PortfolioImageViewSet, 'album')
router.register('appointments', AppointmentViewSet, 'appointments')
router.register('profile', ProfileViewSet, 'profile')
router.register('users', UserViewSet, 'users')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls))
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) \
  + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) \
  + debug_toolbar_urls()
