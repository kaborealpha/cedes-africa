from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from activites.seo import SITEMAPS, robots_txt

admin.site.site_header = "CEDES Africa — administration technique"
admin.site.site_title = "CEDES Africa"

urlpatterns = [
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="sitemap"),
    path("robots.txt", robots_txt, name="robots"),
    path("django-admin/", admin.site.urls),
    path("espace-admin/", include("activites.urls_espace")),
    path("", include("activites.urls_public")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
