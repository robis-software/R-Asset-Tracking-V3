from django.db import models
from plant_management.models import PlantManagement
from business_locations.models import ZoneConfiguration
from status_management.models import StatusModel
from condition_management.models import ConditionModel
from group_management.models import GroupModel
from datetime import datetime
# Create your models here.

class ReaderModel(models.Model):
    bg_id=models.AutoField(primary_key=True)
    bg_code = models.CharField(max_length=255,default=False,null=True)
    # bg_name = models.CharField(max_length=255,default=False,null=True)
    bg_companyid = models.ForeignKey(PlantManagement,on_delete=models.CASCADE,null=True,default=False)
    bg_macaddress = models.CharField(max_length=255,default=False,null=True)
    bg_gatewayname = models.CharField(max_length=255,default=False,null=True)
    bg_webkey = models.CharField(max_length=255,default=False,null=True)
    bg_manufacturer = models.CharField(max_length=255,default=False,null=True)
    bg_createdon = models.DateField(null=True,default=False)
    bg_createdby = models.CharField(max_length=255,default=False,null=True)
    bg_modifiedon = models.DateField(null=True,default=False)
    bg_modifiedby = models.CharField(max_length=255,default=False,null=True)
    bg_zoneid = models.ForeignKey(ZoneConfiguration,on_delete=models.CASCADE,null=True,default=False)
    bg_statusid = models.ForeignKey(StatusModel,on_delete=models.CASCADE,null=True,default=False)
    bg_conditionid = models.ForeignKey(ConditionModel,on_delete=models.CASCADE,null=True,default=False)
    # bg_groupid = models.ForeignKey(GroupModel,on_delete=models.CASCADE,null=True,default=False)
    bg_inorout = models.CharField(max_length=255,default=False,null=True)
    bg_lastupdt = models.DateTimeField(default=False,null=True)