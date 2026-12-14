from plant_management.serializers import PlantManagementSerializer
from plant_management.models import PlantManagement
from django.db.models.query import QuerySet
from business_locations.models import LocationType,SiteConfiguration,AreaConfiguration,ZoneConfiguration
from rest_framework import serializers

class LocationTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LocationType
        fields = ['lc_id',
                  'lc_code',
                  'lc_name',
                  'lc_createdby',
                  'lc_createdon',
                  'lc_companyid'
                  ]
        depth=1

class SiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteConfiguration
        fields = ['sc_id',
                  'sc_code',
                  'sc_name',
                  'sc_createdby',
                  'sc_createdon',
                  'sc_modifiedby',
                  'sc_modifiedon',
                  'sc_notes',
                  'sc_companyid'
                  ]
        depth=1

class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = AreaConfiguration
        fields = ['ar_id',
                  'ar_code',
                  'ar_companyid',
                  'ar_name',
                  'ar_floor',
                  'ar_image',
                  'ar_city',
                  'ar_country',
                  'ar_state',
                  'ar_zipcode',
                  'ar_latitude',
                  'ar_longitude',
                  'ar_sitekey'
                 ]
        depth=1

class ZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = ZoneConfiguration
        fields = ['zn_id',
                  'zn_code',
                  'zn_name',
                  'zn_companyid',
                  'zn_definition',
                  'zn_createdby',
                  'zn_createdon',
                  'zn_modifiedby',
                  'zn_modifiedon',
                  'zn_areaid'
            ]
        depth=1