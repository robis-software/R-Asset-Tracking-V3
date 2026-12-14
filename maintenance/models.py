from django.db import models
from datetime import datetime
from category_management.models import CategoryModel
from item_management.models import ItemModel 

# Create your models here.
class Maintenance(models.Model):
    mnt_id                      = models.AutoField(primary_key=True)
    mnt_code                    = models.CharField(max_length=255, null=True, default=False)
    mnt_category_name_id        = models.ForeignKey(CategoryModel,on_delete=models.CASCADE,null=True,default=False,blank=False)
    mnt_trolley_name            = models.CharField(max_length=255, null=True, default=False, blank= False)
    mnt_maintenance_description = models.CharField(max_length=255, null=True, default=False, blank = False)
    mnt_planned_date            = models.DateField(null=True, default=False, blank = False)
    mnt_remarks                 = models.CharField(max_length=255, null=True, default=None)
    mnt_status                  = models.CharField(max_length=255, null=True, default=None)
    mnt_actual_date             = models.DateField(null=True, default=None)
