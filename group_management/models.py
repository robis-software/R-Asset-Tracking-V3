from django.db import models
from plant_management.models import PlantManagement
# Create your models here.
class GroupModel(models.Model):
    gr_id = models.AutoField(primary_key=True)
    gr_code = models.CharField(max_length=255,null=True,default=False)
    gr_name = models.CharField(max_length=255,null=True,default=False)
    gr_companyid = models.ForeignKey(PlantManagement,on_delete=models.CASCADE,null=True,default=False,blank=True)
    gr_active = models.BooleanField(null=True,default=False)
    gr_notes = models.CharField(max_length=255,null=True,default=False)
    gr_createdon = models.DateField(null=True,default=False)
    gr_createdby = models.CharField(max_length=255,null=True,default=False)
    gr_modifiedon = models.DateField(null=True,default=False)
    gr_modifiedby = models.CharField(max_length=255,null=True,default=False)