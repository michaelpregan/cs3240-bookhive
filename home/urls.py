from django.urls import path
from .views import home, profile_settings, librarian_view, patron_view

urlpatterns = [
    path("", home, name="home"),  # Root URL will show "Hello, World!"
    path("profile-settings/", profile_settings, name="profile_settings"),
    path("librarian-view/", librarian_view, name="librarian_view"),
    path("patron-view/", patron_view, name="patron_view"),
]
