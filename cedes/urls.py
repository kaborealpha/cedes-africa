from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "CEDES Africa — administration technique"
admin.site.site_title = "CEDES Africa"

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("espace-admin/", include("activites.urls_espace")),
    path("", include("activites.urls_public")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
