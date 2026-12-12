"""Référencement : plan du site (sitemap.xml) et robots.txt."""
from django.contrib.sitemaps import Sitemap
from django.http import HttpResponse
from django.urls import reverse

from .models import Activite


class PagesSitemap(Sitemap):
    protocol = "https"
    PAGES = {"public:accueil": (1.0, "weekly"), "public:activites": (0.9, "daily"), "public:expertises": (0.8, "monthly"),
             "public:cabinet": (0.7, "monthly"), "public:contact": (0.6, "yearly")}

    def items(self):
        return list(self.PAGES)

    def location(self, item):
        return reverse(item)

    def priority(self, item):
        return self.PAGES[item][0]

    def changefreq(self, item):
        return self.PAGES[item][1]


class ActivitesSitemap(Sitemap):
    protocol = "https"
    changefreq = "weekly"

    def items(self):
        return Activite.objects.publiees().order_by("-date_debut")

    def lastmod(self, obj):
        return obj.modifie_le

    def priority(self, obj):
        return 0.6 if obj.est_passee else 0.9


class ExpertisesSitemap(Sitemap):
    protocol = "https"
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        from .contenu import EXPERTISES
        return [e["slug"] for e in EXPERTISES]

    def location(self, slug):
        return reverse("public:expertise", args=[slug])


SITEMAPS = {"pages": PagesSitemap, "expertises": ExpertisesSitemap, "activites": ActivitesSitemap}


def robots_txt(request):
    lignes = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /espace-admin/",
        "Disallow: /django-admin/",
        "Disallow: /desabonnement/",
        "Disallow: /sante/",
        "Disallow: /attestations/",
        "Disallow: /*/inscription-enregistree/",
        "",
        f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}",
    ]
    return HttpResponse("\n".join(lignes) + "\n", content_type="text/plain; charset=utf-8")
