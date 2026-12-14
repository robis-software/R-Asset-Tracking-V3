from datetime import date
from django.db import models
from django.contrib.postgres.fields import ArrayField

from category_management.models import CategoryModel

# Create your models here.

# class InvoiceData(models.Model):
#     date = models.DateField(auto_now_add=True)
#     in_category = models.ForeignKey(CategoryModel,on_delete=models.CASCADE,default=False,null=True)
#     in_data = ArrayField(models.CharField(max_length=255),default=False,null=True)