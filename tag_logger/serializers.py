from tag_logger.models import TagLoggerModel
from rest_framework import serializers

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model=TagLoggerModel
        fields=[
                'reader_mac'
                ,'tag_data'
                ]
