from tag_locationtracker.models import TagLocationModel
from rest_framework import serializers

class TagLocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = TagLocationModel
        fields = ['__all__']