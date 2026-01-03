from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

from .swagger import schema_view
from config import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.accounts.urls')),
    path('api/grants/', include('apps.grant.urls')),
    path('api/', include('apps.news.urls')),
    path('', schema_view.with_ui('swagger', cache_timeout=0)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)