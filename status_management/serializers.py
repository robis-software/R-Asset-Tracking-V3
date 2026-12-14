from rest_framework import serializers
from status_management.models import StatusModel

class StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = StatusModel
        fields = ["st_id",
                  "st_code",
                  "st_name",
                  "st_companyid",
                  "st_active",
                  "st_createdon",
                  "st_createdby",
                  "st_modifiedon",
                  "st_modifiedby"
        ]
        depth=1