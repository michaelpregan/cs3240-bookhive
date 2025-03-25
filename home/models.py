from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=255, blank=True, null=True)
    last_name = models.CharField(max_length=255, blank=True, null=True)    
    age = models.PositiveIntegerField(blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, null=True)
    university = models.CharField(max_length=255, blank=True, null=True)
    created_collections = models.ForeignKey('Collection', on_delete=models.CASCADE, blank=True, null=True)

    class UserType(models.TextChoices):
        LIBRARIAN = "librarian"
        PATRON = "patron"
    user_type = models.CharField(max_length=10, choices=UserType.choices, default=UserType.PATRON)

    profile_picture = models.ImageField(upload_to='profile_pictures/', null=True, blank=True)


class Book(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    isbn = models.CharField(max_length=13, blank=True, default="N/A")
    subject = models.CharField(max_length=100, blank=True, null=True)
    publication_year = models.IntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    book_picture = models.ImageField(upload_to='book_pictures/', null=True, blank=True)

    def __str__(self):
        # return self.user.username
        return self.title

class Collection(models.Model):
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_collections')
    title = models.CharField(max_length=255)
    description = models.TextField()
    books = models.ManyToManyField(Book, blank=True, related_name='book_collections')
    authorized_users = models.ManyToManyField(User, blank=True, related_name='authorized_collections')

    class CollectionType(models.TextChoices):
        PUBLIC = "public"
        PRIVATE = "private"
    collection_type = models.CharField(max_length=10, choices=CollectionType.choices, default=CollectionType.PUBLIC)

    def __str__(self):
        # return self.user.username
        return self.title

    def user_has_access(self, user):
        """
        Returns True if the user has access to this collection.
        Public collections are accessible to everyone.
        For private collections, only the owner or users in the authorized_users list have access.
        """
        if self.collection_type == self.CollectionType.PUBLIC:
            return True

        return user == self.owner or user in self.authorized_users.all()