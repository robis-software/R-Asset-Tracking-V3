from django.db import models
from plant_management.models import PlantManagement
from item_management.models import ItemModel

# Create your models here.
class PreventiveModel(models.Model):
    pmt_id = models.AutoField(primary_key=True)
    pmt_code = models.CharField(max_length=255,null=True,default=False)
    pmt_tomail=models.EmailField(max_length=255,null=True,default=False)
    pmt_ccmail=models.EmailField(max_length=255,null=True,default=False)
    pmt_approvermail=models.EmailField(max_length=255,null=True,default=False)
    pmt_subject=models.CharField(max_length=255,null=True,default=False)
    pmt_priority=models.CharField(max_length=255,null=True,default=False)
    pmt_message=models.CharField(max_length=255,null=True,default=False)
    pmt_plant = models.ForeignKey(PlantManagement,on_delete=models.CASCADE,null=True,default=False)

class TicketModel(models.Model):
    tkt_id=models.AutoField(primary_key=True)
    tkt_ticketcode = models.CharField(max_length=255,default=None,null=True,blank=True)
    tkt_gatewayname   = models.CharField(max_length=255,default=None,null=True,blank=True)
    tkt_description   = models.CharField(max_length=255,default=None,null=True,blank=True)
    tkt_ticketstatus  = models.CharField(max_length=255,default=False,null=True,blank=True)
    tkt_issuedatetime = models.CharField(max_length=255,default=False,null=True,blank=True)
    tkt_remarks = models.CharField(max_length=255,default=False,null=True,blank=True)

class RepairModel(models.Model):
    pmtype=models.CharField(max_length=255,default=None,null=True,blank=True)
    rpr_id=models.AutoField(primary_key=True)
    rpr_estimate=models.DecimalField(max_digits=255,decimal_places=10,default=False,null=True,blank=True)
    rpr_executedby=models.CharField(max_length=255,null=True,blank=True,default=False)
    rpr_excutedcost=models.DecimalField(max_digits=255,decimal_places=10,default=False,null=True,blank=True)
    rpr_executedon=models.DateField(default=False,null=True,blank=True)
    rpr_item=models.ForeignKey(ItemModel,on_delete=models.CASCADE,null=True,default=False)
    rpr_location=models.CharField(max_length=255,null=True,blank=True,default=False)
    rpr_notes=models.CharField(max_length=255,null=True,blank=True,default=False)
    rpr_planon=models.DateField(default=False,null=True,blank=True)
    rpr_status=models.CharField(max_length=255,null=True)
    rpr_type=models.CharField(max_length=255,null=True)
    rpr_plant=models.ForeignKey(PlantManagement,on_delete=models.CASCADE,null=True,default=False)
