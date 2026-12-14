from django.db import models

# Create your models here.
class ReaderSupporterModel(models.Model):
    rs_id=models.AutoField(primary_key=True)
    rs_reader_mac=models.CharField(max_length=255, blank=True,default=None, null=True)
    rs_tag_data=models.JSONField(blank=True, null=True,default=None)
    # tl_lastupdate=models.DateTimeField(null=True, blank=True, default=None)