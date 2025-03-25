from django.urls import path
from .views import home, profile_settings, librarian_view, patron_view, CollectionListView, CollectionDetailView, CollectionCreateView
from . import views

urlpatterns = [
    path("", home, name="home"),  # Root URL will show "Hello, World!"
    path("profile-settings/", profile_settings, name="profile_settings"),
    path("librarian-view/", librarian_view, name="librarian_view"),
    path("patron-view/", patron_view, name="patron_view"),
    path('add-book/', views.add_book, name='add_book'),
    path('learn-more/', views.learn_more, name='learn_more'),
    path("book/<int:book_id>/", views.book_detail, name="book_detail"),
    path('collections/', CollectionListView.as_view(), name='collection-list'),
    path('collections/new/', CollectionCreateView.as_view(), name='collection-create'),
    path('collections/<int:pk>/', CollectionDetailView.as_view(), name='collection-detail')
]
