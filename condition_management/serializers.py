from rest_framework import serializers
from condition_management.models import ConditionModel

class ConditionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConditionModel
        fields = ["cdn_id",
                  "cdn_icon",
                  "cdn_code",
                  "cdn_name",
                  "cdn_companyid",
                  "cdn_active",
                  "cdn_createdon",
                  "cdn_createdby",
                  "cdn_modifiedon",
                  "cdn_modifiedby"
        ]
        depth=1