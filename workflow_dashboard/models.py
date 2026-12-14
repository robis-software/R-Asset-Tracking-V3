from django.db import models
from django.contrib.postgres.fields import ArrayField
from status_management.models import StatusModel
from condition_management.models import ConditionModel
from category_management.models import CategoryModel
from item_management.models import ItemModel
from plant_management.models import PlantManagement

# Create your models here.
class WorkflowModel(models.Model):
    wfid = models.AutoField(primary_key=True)
    wfeventcode = models.CharField(max_length=255,default=False,null=True)
    wfeventname = models.CharField(max_length=255,default=False,null=True)
    wfeventgroup = models.CharField(max_length=255,default=False,null=True)
    wfresetinterval = models.IntegerField(default=False,null=True)
    wfpriority = models.CharField(max_length=255,default=False,null=True)
    wfactive = models.BooleanField(default=False,null=True)
    wfdescription = models.CharField(max_length=255,default=False,null=True)
    wfalertmessage = models.CharField(max_length=255,default=False,null=True)
    wfcorrectmessage = models.CharField(max_length=255,default=False,null=True)
    wfcreatedon = models.DateField(default=False,null=True)
    wfcreatedby = models.CharField(max_length=255,default=False,null=True)
    wfmodifiedon = models.DateField(default=False,null=True)
    wfmodifiedby = models.CharField(max_length=255,default=False,null=True)
    # sstatus = models.ForeignKey(StatusModel,on_delete=models.CASCADE,null=True,default=False)
    # scondition = models.ForeignKey(ConditionModel,on_delete=models.CASCADE,default=False,null=True)
    # sclassification = models.BooleanField(default=False,null=True)
    # scategory = models.ForeignKey(CategoryModel,on_delete=models.CASCADE,default=False,null=True)
    # sitem = models.ForeignKey(ItemModel,on_delete=models.CASCADE,default=False,null=True)
    wfdays = models.IntegerField(default=False,null=True)
    wfmins = models.IntegerField(default=False,null=True)
    wfhrs = models.IntegerField(default=False,null=True)
    atoemail = models.EmailField(default=False,null=True)
    accmail = models.EmailField(default=False,null=True)
    asubject = models.CharField(max_length=255,default=False,null=True)
    apriority = models.CharField(max_length=255,default=False,null=True)
    amessage = models.CharField(max_length=255,default=False,null=True)
    stime = models.CharField(max_length=255,default=False,null=True)
    schedule_days = ArrayField(models.CharField(max_length=255),default=False,null=True)
    wfplantname = models.ForeignKey(PlantManagement,on_delete=models.CASCADE,default=False,null=True)
    rmeacht = models.IntegerField(default=False,null=True)
    wftype = models.CharField(max_length=255,default=False,null=True)

class TicketModel(models.Model):
    tm_id = models.AutoField(primary_key=True)
    tm_code = models.CharField(max_length=255,null=True,default=False)
    tm_description = models.CharField(max_length=255,default=False,null=True)
    tm_createdon   = models.CharField(max_length=255,default=False,null=True)
    tm_createdby   = models.CharField(max_length=255,default=False,null=True)
    tm_status      = models.CharField(max_length=255,default=False,null=True)
    tm_modifiedby  = models.CharField(max_length=255,default=False,null=True)