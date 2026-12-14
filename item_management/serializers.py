from item_management.models import ItemModel
from rest_framework import serializers
from django import forms
from .models import FileUpload

class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemModel
        fields = ["im_id",
                  "im_code",
                  "im_name",
                #   "im_active",
                  "im_categoryid",
                  "im_conditionid",
                  "im_statusid",
                  "im_areaid",
                  "im_siteid",
                  "im_zonecurrentid",
                  "im_zonehomeid",
                  "im_model",
                  "im_companyid",
                  "im_beaconid",
                  "wr_expireson",
                  "br_name",
                  "br_lastservice",
                  "br_ponumber",
                  "br_itemdesc",
                  "im_lastupdated",
                  "im_firstupdate",
                  "im_btry_prcnt",
                  "im_battery",
                  "im_temp",
                  "im_assetcode",
                  "im_liveimage",
                  "im_auditreport",
                  "im_purchaseOrder"
        ]
        depth=5

# model = FileUpload
# fields = ['im_liveimage', 'im_purchaseOrder', 'im_auditreport','im_code']
class FileUploadForm(forms.ModelForm):
  class Meta:
    model = ItemModel
    fields = ['im_liveimage', 'im_purchaseOrder', 'im_auditreport','im_code']

# class 