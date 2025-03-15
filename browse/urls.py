from django.urls import path
from .views import browse_home

urlpatterns = [
    path('', browse_home, name='browse'),
]