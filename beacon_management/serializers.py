from beacon_management.models import BeaconModel
from rest_framework import serializers

class BeaconSerializer(serializers.ModelSerializer):
    class Meta:
        model=BeaconModel
        fields=["bcn_id",
                "bcn_code",
                "bcn_macid"
        ]