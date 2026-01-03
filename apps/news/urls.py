from rest_framework.routers import SimpleRouter
from .views import NotificationViewSet, NewsViewSet

router = SimpleRouter()
router.register('notifications', NotificationViewSet, basename='notification')
router.register('news', NewsViewSet, basename='news')

urlpatterns = router.urls
