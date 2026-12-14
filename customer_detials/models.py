from django.db import models

# Create your models here.
class customer_detials(models.Model):
    Ct_id      = models.AutoField(primary_key=True)
    ct_name    = models.CharField(max_length=255,default=False,null=True)
    ct_email   = models.CharField(max_length=255,default=False,null=True)
    ct_company = models.CharField(max_length=255,default=False,null=True)
    ct_country = models.CharField(max_length=255,default=False,null=True)
    ct_phone   = models.IntegerField(null=True,default=False,blank=True)