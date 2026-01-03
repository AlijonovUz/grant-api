import re

from django.core.validators import MinLengthValidator, MaxLengthValidator
from rest_framework import serializers

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.translation import gettext_lazy as _

from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Education


class EducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Education
        fields = ('id', 'name_uz', 'name_en', 'name_ru')
        read_only_fields = ('id',)
        extra_kwargs = {
            "name_uz": {
                "required": True
            },
            "name_en": {
                "required": True
            },
            "name_ru": {
                "required": True
            }
        }


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'phone', 'education', 'university', 'degree', 'role',
                  'is_active')
        read_only_fields = ('id', 'role', 'is_active')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['education'] = EducationSerializer(instance.education).data if instance.education else None
        data['phone'] = data['phone'] or None
        data['university'] = data['university'] or None
        data['degree'] = data['degree'] or None
        return data


class RegisterSerializer(serializers.ModelSerializer):
    password1 = serializers.CharField(min_length=8, max_length=128, write_only=True)
    password2 = serializers.CharField(min_length=8, max_length=128, write_only=True)

    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'phone', 'education', 'university', 'degree', 'password1',
                  'password2')
        read_only_fields = ('id',)
        extra_kwargs = {
            "education": {
                "required": True
            },
            "university": {
                "required": True
            },
            "degree": {
                "required": True
            }
        }

    def validate_phone(self, value):
        pattern = r'^\+998\d{9}$'
        if not re.match(pattern, value):
            raise serializers.ValidationError(_("Invalid phone number format"))
        return value

    def validate_first_name(self, value):
        if not value.isalpha():
            raise serializers.ValidationError(
                _("First name must contain alphabetic characters only. No digits or symbols allowed.")
            )
        return value

    def validate_last_name(self, value):
        if not value.isalpha():
            raise serializers.ValidationError(
                _("Last name must contain alphabetic characters only. No digits or symbols allowed.")
            )
        return value

    def validate(self, attrs):
        password1 = attrs.get('password1')
        password2 = attrs.get('password2')

        if password1 != password2:
            raise serializers.ValidationError({"password": _("The two password fields didn't match.")})

        try:
            validate_password(password1, self.instance)
        except DjangoValidationError as e:
            raise serializers.ValidationError({
                "password": [_(msg) for msg in e.messages]
            })

        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password1')
        return User.objects.create_user(password=password, **validated_data)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        validators=[
            MinLengthValidator(8, message=_("Ensure this field has at least %(limit_value)d characters.")),
            MaxLengthValidator(128, message=_("Ensure this field has no more than %(limit_value)d characters."))
        ]
    )
    new_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        validators=[
            MinLengthValidator(8, message=_("Ensure this field has at least %(limit_value)d characters.")),
            MaxLengthValidator(128, message=_("Ensure this field has no more than %(limit_value)d characters."))
        ]
    )
    confirm_new_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        validators=[
            MinLengthValidator(8, message=_("Ensure this field has at least %(limit_value)d characters.")),
            MaxLengthValidator(128, message=_("Ensure this field has no more than %(limit_value)d characters."))
        ]
    )

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError(_("Old password is incorrect."))
        return value

    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_new_password']:
            raise serializers.ValidationError({
                'password': _("The two password fields didn't match.")
            })
        if attrs['old_password'] == attrs['new_password']:
            raise serializers.ValidationError({
                'password': _("New password must be different from the old one.")
            })

        try:
            validate_password(attrs['new_password'], user=self.context['request'].user)
        except DjangoValidationError as e:
            raise serializers.ValidationError({'password': [_(msg) for msg in e.messages]})

        return attrs

    def save(self, **kwargs):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()

        refresh = RefreshToken.for_user(user)

        return {
            "token": {
                "access": str(refresh.access_token),
                "refresh": str(refresh)
            },
            "user": UserSerializer(user).data,
            "message": _("Password successfully changed.")
        }