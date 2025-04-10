from django.urls import path
from .views import (
    home, profile_settings, librarian_view, patron_view, 
    add_book, add_collection, book_detail, 
    edit_book, delete_book, edit_collection, delete_collection,
    learn_more, collection_detail, add_authorized_users, borrowed_books, upgrade_to_librarian, list_patrons
)

urlpatterns = [
    path('', home, name='home'),
    path('profile-settings/', profile_settings, name='profile_settings'),

    path('borrowed-books/', borrowed_books, name='borrowed_books'),

    path('librarian/', librarian_view, name='librarian_view'),
    path('patron/', patron_view, name='patron_view'),
    path('add-book/', add_book, name='add_book'),
    path('add-collection/', add_collection, name='add_collection'),
    path('book/<int:book_id>/', book_detail, name='book_detail'),
    path('edit-book/<int:book_id>/', edit_book, name='edit_book'),
    path('delete-book/<int:book_id>/', delete_book, name='delete_book'),
    path('edit-collection/<int:collection_id>/', edit_collection, name='edit_collection'),
    path('delete-collection/<int:collection_id>/', delete_collection, name='delete_collection'),
    path('learn-more/', learn_more, name='learn_more'),
    path('collection/<int:collection_id>/', collection_detail, name='collection_detail'),  # New route
    path('collections/<int:collection_id>/add-authorized-users/', add_authorized_users, name='add_authorized_users'),
    path('patrons/', list_patrons, name='list_patrons'),
    path('upgrade-user/<int:user_id>', upgrade_to_librarian, name='upgrade_to_librarian'),
]