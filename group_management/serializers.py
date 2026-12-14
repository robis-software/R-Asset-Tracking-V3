from group_management.models import GroupModel
from rest_framework import serializers

class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroupModel
        fields = ["gr_id",
                  "gr_code",
                  "gr_name",
                  "gr_companyid",
                  "gr_active",
                  "gr_notes",
                  "gr_createdon",
                  "gr_createdby",
                  "gr_modifiedon",
                  "gr_modifiedby"
        ]
        depth = 1