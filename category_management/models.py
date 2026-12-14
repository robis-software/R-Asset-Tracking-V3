from plant_management.models import PlantManagement
from django.db import models
from plant_management.models import PlantManagement
from django.contrib.postgres.fields import ArrayField

# Create your models here.
class CategoryModel(models.Model):
    cm_id = models.AutoField(primary_key=True)
    cm_code = models.CharField(max_length=255,default=False,null=True)
    cm_name = models.CharField(max_length=255,default=False,null=True)
    cm_companyid = models.ForeignKey(PlantManagement,on_delete=models.CASCADE,blank=True,null=True,default=False)
    cm_active = models.BooleanField(default=False,null=True)
    # cm_special = models.BooleanField(default=False,null=True)
    cm_notes = models.CharField(max_length=255,default=False,null=True)
    cm_createdon = models.DateField(null=True,default=False)
    # cm_createdby = models.CharField(max_length=255,default=False,null=True)
    # cm_modifiedon = models.DateField(null=True,default=False)
    # cm_modifiedby = models.CharField(max_length=255,default=False,null=True)
    cm_maintenance_parameters = ArrayField(models.CharField(max_length=255), default=list, null =True)
    cm_unitname = models.CharField(max_length=255,default=False,null=True)
    cm_vendorname = models.CharField(max_length=255,default=False,null=True)