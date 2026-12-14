from django.db import models
from django.db import models
from category_management.models import CategoryModel
# from .serializers import ItemSerializer
from condition_management.models import ConditionModel
from status_management.models import StatusModel
from business_locations.models import ZoneConfiguration,AreaConfiguration,SiteConfiguration
from plant_management.models import PlantManagement
from datetime import datetime

# Create your models here.
class BeaconModel(models.Model):
    bcn_id = models.AutoField(primary_key=True)
    bcn_code = models.CharField(max_length=255,default=False,null=True)
    bcn_macid = models.CharField(max_length=255,default=False,null=True)
    # bcn_uuid = models.CharField(max_length=255,default=False,null=True)