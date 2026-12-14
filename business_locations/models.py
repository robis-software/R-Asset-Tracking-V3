from django.db import models
from plant_management.models import PlantManagement

# Create your models here.
class LocationType(models.Model):
    lc_id = models.AutoField(primary_key=True)
    lc_code = models.CharField(max_length=255,default=False,null=True)
    lc_name = models.CharField(max_length=255,default=False,null=True)
    lc_createdby = models.CharField(max_length=255,default=False,null=True)
    lc_createdon = models.DateField(default=False,null=True)
    lc_companyid = models.ForeignKey(PlantManagement,on_delete=models.CASCADE,blank=True,null=True,default=False)

    def __str__(self):
        return self.lc_name

class SiteConfiguration(models.Model):
    sc_id = models.AutoField(primary_key=True)
    sc_code = models.CharField(max_length=255, default=False, null=True)
    sc_name = models.CharField(max_length=255, default=False, null=True)
    sc_createdby = models.CharField(max_length=255, default=False, null=True)
    sc_createdon = models.DateField(default=False, null=True)
    sc_modifiedby = models.CharField(max_length=255, default=False, null=True)
    sc_modifiedon = models.DateField(default=False, null=True)
    sc_notes = models.CharField(max_length=255, default=False, null=True)
    sc_companyid = models.ForeignKey(PlantManagement,on_delete=models.SET_NULL,blank=True,null=True,default=False)

    def __str__(self):
        return self.sc_name

class AreaConfiguration(models.Model):
    ar_id = models.AutoField(primary_key=True)
    ar_code = models.CharField(max_length=255,default=False, null=True)
    ar_companyid = models.ForeignKey(PlantManagement,on_delete=models.SET_NULL,blank=True,null=True,default=False)
    ar_name = models.CharField(max_length=255,default=False,null=True)
    ar_floor = models.IntegerField(default=False,null=True)
    ar_image = models.CharField(max_length=255,default=False,null=True)
    ar_city = models.CharField(max_length=255,default=False,null=True)
    ar_country = models.CharField(max_length=255,default=False,null=True)
    ar_state = models.CharField(max_length=255,default=False,null=True)
    ar_zipcode = models.IntegerField(default=False,null=True)
    ar_latitude = models.CharField(max_length=255,default=False,null=True)
    ar_longitude = models.CharField(max_length=255,default=False,null=True)
    ar_sitekey = models.ForeignKey(SiteConfiguration,on_delete=models.SET_NULL,blank=True,null=True,default=False)

class ZoneConfiguration(models.Model):
    zn_id = models.AutoField(primary_key=True)
    zn_code = models.CharField(max_length=255,default=False,null=True)
    zn_name = models.CharField(max_length=255,default=False,null=True)
    zn_companyid = models.ForeignKey(PlantManagement,on_delete=models.CASCADE,blank=True,null=True,default=False)
    zn_definition = models.CharField(max_length=255,default=False,null=True)
    zn_createdby = models.CharField(max_length=255,default=False,null=True)
    zn_createdon = models.DateField(default=False,null=True)
    zn_modifiedby = models.CharField(max_length=255,default=False,null=True)
    zn_modifiedon = models.DateField(default=False,null=True)
    zn_areaid = models.ForeignKey(SiteConfiguration,on_delete=models.CASCADE,blank=True,null=True,default=False)
    zn_latitude = models.CharField(max_length=255,default=False,null=True)
    zn_longitude = models.CharField(max_length=255,default=False,null=True)

