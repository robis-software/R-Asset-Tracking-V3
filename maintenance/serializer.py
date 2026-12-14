from maintenance.models import Maintenance
from rest_framework import serializers

class MaintenanceSerializer(serializers.ModelSerializer):
    class Meta:
        model= Maintenance
        fields= "__all__"
        depth = 1