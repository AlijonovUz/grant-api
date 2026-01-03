from rest_framework import serializers
from .models import Notification, News


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'message', 'is_read', 'created_at')
        read_only_fields = ['id', 'message', 'created_at']


class NewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = News
        fields = ('id', 'title_uz', 'title_ru', 'title_en', 'description_uz', 'description_ru', 'description_en', 'image', 'is_published', 'created_at')
        read_only_fields = ['id', 'created_at']
        extra_kwargs = {
            'title_uz': {'required': True},
            'title_ru': {'required': True},
            'title_en': {'required': True},
            'description_uz': {'required': True},
            'description_ru': {'required': True},
            'description_en': {'required': True},
        }