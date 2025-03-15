from django.urls import path
from .views import browse_home
from . import views

urlpatterns = [
    path('', browse_home, name='browse'),
    path('book/<int:book_id>/', views.book_detail, name='book_detail'),
]