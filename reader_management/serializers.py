from rest_framework import serializers
from reader_management.models import ReaderModel

class ReaderSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReaderModel
        fields =["bg_id",
                 "bg_code",
                 "bg_companyid",
                 "bg_macaddress",
                 "bg_gatewayname",
                 "bg_webkey",
                 "bg_manufacturer",
                 "bg_createdon",
                 "bg_createdby",
                 "bg_modifiedon",
                 "bg_modifiedby",
                 "bg_zoneid",
                 "bg_statusid",
                 "bg_conditionid",
                 "bg_inorout",
                 "bg_lastupdt"
        ]
        depth = 5