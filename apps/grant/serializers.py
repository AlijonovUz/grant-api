from django.utils.translation import gettext_lazy as _

from rest_framework import serializers
from apps.accounts.serializers import EducationSerializer, UserSerializer
from .models import Grant, GrantSubmission, GrantDocument


class GrantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Grant
        fields = '__all__'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['study_level'] = EducationSerializer(instance.study_level).data
        return data

class GrantDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = GrantDocument
        fields = '__all__'


class GrantSubmissionSerializer(serializers.ModelSerializer):
    documents = GrantDocumentSerializer(many=True, read_only=True)
    grant = GrantSerializer(read_only=True)
    user = UserSerializer(read_only=True)

    class Meta:
        model = GrantSubmission
        fields = '__all__'
        read_only_fields = ('user', 'status')