from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Notification, News
from .serializers import NotificationSerializer, NewsSerializer
from apps.accounts.permissions import IsAdminOrReadOnly


class NotificationViewSet(ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    throttle_scope = 'notification'

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=['patch'])
    def read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save(update_fields=['is_read'])
        return Response({'status': 'read'})

    @action(detail=False, methods=['patch'])
    def read_all(self, request):
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({'status': 'all_read'})


class NewsViewSet(ReadOnlyModelViewSet):
    serializer_class = NewsSerializer
    permission_classes = [IsAdminOrReadOnly]
    throttle_scope = 'news'

    def get_queryset(self):
        return News.objects.filter(is_published=True)
