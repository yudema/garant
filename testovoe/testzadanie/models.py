from django.db import models
from django.contrib.auth.models import User

class Item(models.Model):
    itemName = models.CharField(max_length=255)
    itemDescription = models.TextField()
    itemUser = models.ForeignKey(User, on_delete=models.CASCADE, related_name='items')

    def __str__(self):
        return self.itemName
