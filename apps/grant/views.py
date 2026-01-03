from django.db import transaction
from django.utils.translation import gettext_lazy as _

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser

from .models import Grant, GrantSubmission, GrantDocument
from .serializers import (
    GrantSerializer,
    GrantSubmissionSerializer,
    GrantDocumentSerializer
)
from apps.accounts.permissions import IsAdminOrReadOnly, IsAdminUser
from apps.accounts.models import User
from apps.news.models import Notification


class GrantViewSet(ModelViewSet):
    queryset = Grant.objects.all()
    serializer_class = GrantSerializer
    permission_classes = [IsAdminOrReadOnly]
    throttle_scope = 'grant'


class GrantSubmissionViewSet(ModelViewSet):
    serializer_class = GrantSubmissionSerializer
    permission_classes = [IsAuthenticated]
    throttle_scope = 'grant_submission'

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return GrantSubmission.objects.all()
        return GrantSubmission.objects.filter(user=user)

    @action(detail=True, methods=['patch'], permission_classes=[IsAdminUser])
    def approve(self, request, pk=None):
        submission = self.get_object()

        if submission.status == 'approved':
            return Response(
                {'detail': _('This application is already approved.')},
                status=status.HTTP_400_BAD_REQUEST
            )

        submission.status = 'approved'
        submission.save(update_fields=['status'])

        transaction.on_commit(lambda: Notification.objects.create(
            user=submission.user,
            message=_('Your application for "%(grant)s" was approved') % {
                'grant': submission.grant.title
            }
        ))

        return Response({'status': 'approved'}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['patch'], permission_classes=[IsAdminUser])
    def reject(self, request, pk=None):
        submission = self.get_object()

        if submission.status == 'rejected':
            return Response(
                {'detail': _('This application is already rejected.')},
                status=status.HTTP_400_BAD_REQUEST
            )

        submission.status = 'rejected'
        submission.comment = request.data.get('comment', '')
        submission.save(update_fields=['status', 'comment'])

        transaction.on_commit(lambda: Notification.objects.create(
            user=submission.user,
            message=_('Your application for "%(grant)s" was rejected') % {
                'grant': submission.grant.title
            }
        ))

        return Response({'status': 'rejected'}, status=status.HTTP_200_OK)


class GrantDocumentViewSet(ModelViewSet):
    serializer_class = GrantDocumentSerializer
    permission_classes = (IsAuthenticated,)
    parser_classes = [MultiPartParser, FormParser]
    throttle_scope = 'grant_document'

    def get_queryset(self):
        return GrantDocument.objects.filter(
            submission__user=self.request.user
        )

    def perform_create(self, serializer):
        document = serializer.save()

        submission = document.submission
        if submission.status == 'rejected':
            submission.status = 'pending'
            submission.save(update_fields=['status'])

            admins = User.objects.filter(role='admin')

            Notification.objects.bulk_create([
                Notification(
                    user=admin,
                    message=_(
                        'Documents were updated for "%(grant)s". Please review again.'
                    ) % {
                                'grant': submission.grant.title
                            }
                )
                for admin in admins
            ])
