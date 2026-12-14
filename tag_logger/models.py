from django.db import models

# Create your models here.
class TagLoggerModel(models.Model):
    tl_id=models.AutoField(primary_key=True)
    tl_reader_mac=models.CharField(max_length=255, blank=True,default=None, null=True)
    tl_tag_data=models.JSONField(blank=True, null=True,default=None)
    tl_lastupdate=models.DateTimeField(null=True, blank=True, default=None)

