from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    category = models.CharField(max_length=100)
    cover_image_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.title
