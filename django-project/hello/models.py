from django.db import models
from django.db import models


class User(models.Model):
    idUser = models.AutoField(primary_key=True)
    userName = models.CharField(max_length=255, unique=True)
    password = models.CharField(max_length=255)
    token = models.CharField(max_length=1024, null=True, blank=True)

    def __str__(self):
        return self.userName
