from rest_framework.routers import SimpleRouter

from .views import *

router = SimpleRouter()
router.register('grants', GrantViewSet)
router.register('submissions', GrantSubmissionViewSet, basename='submission')
router.register('documents', GrantDocumentViewSet, basename='document')

urlpatterns = router.urls