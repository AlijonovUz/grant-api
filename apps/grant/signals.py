from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model

from .models import GrantSubmission
from apps.news.models import Notification

User = get_user_model()


@receiver(post_save, sender=GrantSubmission)
def grant_submission_created(sender, instance, created, **kwargs):
    if not created:
        return

    admins = User.objects.filter(role='admin')
    Notification.objects.bulk_create([
        Notification(
            user=admin,
            message=_('New application for "%(grant)s"') % {
                'grant': instance.grant.title
            }
        )
        for admin in admins
    ])

    Notification.objects.create(
        user=instance.user,
        message=_(
            'Your application for "%(grant)s" has been submitted and is under review'
        ) % {
            'grant': instance.grant.title
        }
    )