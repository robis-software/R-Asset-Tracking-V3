from plant_management.models import PlantManagement
from rest_framework import serializers


class PlantManagementSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlantManagement
        fields = ['pmid',
                  'pmcode',
                  'pmcompanyname',
                  'pmmaxsites',
                  'pmmaxarea',
                  'pmmaxzone',
                  'pmmaxgateway',
                  'pmmaxbeacons',
                  'pmmaxusers']