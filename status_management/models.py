from django.db import models
from plant_management.models import PlantManagement

# Create your models here.
class StatusModel(models.Model):
    st_id=models.AutoField(primary_key=True)
    st_code = models.CharField(max_length=255,default=False,null=True)
    st_name = models.CharField(max_length=255,default=False,null=True)
    st_companyid = models.ForeignKey(PlantManagement,on_delete=models.CASCADE,null=True,default=False)
    st_active = models.BooleanField(default=False,null=True)
    st_createdon = models.DateField(default=False,null=True)
    st_createdby = models.CharField(max_length=255,default=False,null=True)
    st_modifiedon = models.DateField(default=False,null=True)
    st_modifiedby = models.CharField(max_length=255,default=False,null=True)