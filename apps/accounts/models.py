from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import PermissionsMixin
from django.core.validators import MaxLengthValidator
from django.utils.translation import gettext_lazy as _
from django.db import models

from .managers import UserManager


class Education(models.Model):
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (
        ("student", "Student"),
        ("admin", "Admin"),
    )

    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=255)
    last_name = models.CharField(max_length=255)
    phone = models.CharField(validators=[
        MaxLengthValidator(
            13,
            message=_("Ensure this field has no more than %(limit_value)d characters.")
        )
    ])
    education = models.ForeignKey(Education, null=True, on_delete=models.SET_NULL, related_name='users')
    university = models.CharField(max_length=150)
    degree = models.CharField(max_length=150)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    objects = UserManager()

    def get_fullname(self):
        return "%s %s" % (self.first_name, self.last_name)

    def __str__(self):
        return self.email