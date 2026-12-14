from rest_framework import serializers
from category_management.models import CategoryModel

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoryModel
        fields = ["cm_id",
                  "cm_code",
                  "cm_name",
                  "cm_companyid",
                  "cm_active",
                #   "cm_special",
                  "cm_notes",
                  "cm_createdon",
                #   "cm_createdby",
                #   "cm_modifiedon",
                #   "cm_modifiedby",
                  "cm_vendorname",
                  "cm_unitname"
                 ]
        depth = 1