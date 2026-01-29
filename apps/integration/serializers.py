from rest_framework import serializers
from .models import LocalData

class LocalDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = LocalData
        fields = '__all__'

class CombinedDataSerializer(serializers.Serializer):
    local_data = LocalDataSerializer(many=True)
    external_users = serializers.ListField()
