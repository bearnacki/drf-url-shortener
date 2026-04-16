from django.db import models


class ShortURL(models.Model):
    code = models.CharField(max_length=10, unique=True)
    original_url = models.URLField(max_length=2048)
    created_at = models.DateTimeField(auto_now_add=True)
