from django.urls import path
from rest_framework.routers import SimpleRouter
from .views import *

router = SimpleRouter()
router.register('education', EducationViewSet)

urlpatterns = [
  path("register/", RegisterView.as_view()),
  path("login/", LoginView.as_view()),
  path("users/", UserListCreateAPIView.as_view()),
  path("users/<int:pk>/", UserRetrieveUpdateAPIView.as_view()),
  path("change-password/", ChangePasswordView.as_view()),
] + router.urls
