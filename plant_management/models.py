from django.db import models


# Create your models here.
class PlantManagement(models.Model):
    pmid = models.AutoField(primary_key=True)
    pmcode = models.CharField(max_length=255,default=False,null=True)
    pmcompanyname = models.CharField(max_length=255,default=False,null=True)
    pmmaxsites = models.IntegerField(default=False,null=True)
    pmmaxarea = models.IntegerField(default=False,null=True)
    pmmaxzone = models.IntegerField(default=False,null=True)
    pmmaxgateway = models.IntegerField(default=False,null=True)
    pmmaxbeacons = models.IntegerField(default=False,null=True)
    pmmaxusers = models.IntegerField(default=False,null=True)

    def __str__(self):
        return self.pmcompanyname
