from django.db import models
from plant_management.models import PlantManagement
# Create your models here.

class ConditionModel(models.Model):
    cdn_id = models.AutoField(primary_key=True)
    cdn_icon = models.CharField(max_length=255,default=False,null=True)
    cdn_code = models.CharField(max_length=255,default=False,null=True)
    cdn_name = models.CharField(max_length=255,default=False,null=True)
    cdn_companyid = models.ForeignKey(PlantManagement,on_delete=models.CASCADE,null=True,default=False)
    cdn_active = models.BooleanField(default=False,null=True)
    cdn_createdon = models.DateField(default=False,null=True)
    cdn_createdby = models.CharField(max_length=255,default=False,null=True)
    cdn_modifiedon = models.DateField(default=False,null=True)
    cdn_modifiedby = models.CharField(max_length=255,default=False,null=True)