from django.db import models
from datetime import datetime
# class MytypeField(models.Field):
#     def db_type(self, connection):
#         return 'timestamp'

# Create your models here.
class TagLocationModel(models.Model):
    tg_id = models.AutoField(primary_key=True)
    # tg_date = models.DateField(null=True, default=False)
    tg_name = models.CharField(max_length=255,null=True,default=False)
    tg_mac = models.CharField(max_length=255,null=True,default=False)
    tg_stlocation = models.CharField(max_length=255,null=True,default=False)
    tg_endlocation = models.CharField(max_length=255,null=True,default=False)
    tg_starttime = models.DateTimeField(null=True,default=False)
    tg_endtime = models.DateTimeField(null=True,default=False)
    tg_dwelltime = models.DurationField(null=True, default=False)