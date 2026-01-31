from django.db import models

# Create your models here.
class Student(models.Model):
    s_id = models.IntegerField(unique=True)
    s_name = models.CharField(max_length=64)
    s_dept = models.CharField(max_length=128)

