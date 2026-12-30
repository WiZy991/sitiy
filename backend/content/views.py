import os

from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import Category, Product
from delivery.models import PickupPoint, ShopSettings
from loyalty.models import LoyaltySettings

from .models import FaqItem, HomeAdvantage, MenuItem, Page, SiteSettings


class HomeContentView(APIView):
    def get(self, request):
        site = SiteSettings.load()
        shop = ShopSettings.load()
        loyalty = LoyaltySettings.load()
        return Response(
            {
                "site": {
                    "name": site.site_name,
                    "tagline": site.tagline,
                    "brand_subtitle": site.brand_subtitle,
                    "about_short": site.about_short,
                    "footer_text": site.footer_text,
                    "cookie_text": site.cookie_text,
                    "search_placeholder": site.search_placeholder,
                    "catalog_title": site.catalog_title,
                    "hits_title": site.hits_title,
                    "new_title": site.new_title,
                    "promo_title": site.promo_title,
                    "faq_title": site.faq_title,
                    "manufacturers_title": site.manufacturers_title,
                    "seo_title": site.default_seo_title,
                    "seo_description": site.default_seo_description,
                    "carousel_autoplay": site.carousel_autoplay,
                    "carousel_interval": site.carousel_interval,
                },
                "shop": {
                    "phone": shop.phone,
                    "email": shop.email,
                    "work_hours": shop.work_hours,
                    "opens_at": shop.opens_at.strftime("%H:%M"),
                    "closes_at": shop.closes_at.strftime("%H:%M"),
                    "city_delivery_price": shop.city_delivery_price,
                    "free_delivery_from": shop.free_delivery_from,
                    "min_order_amount": shop.min_order_amount,
                },
                "loyalty": {
                    "is_enabled": loyalty.is_enabled,
                    "cashback_percent": loyalty.cashback_percent,
                },
                "pickup_points": list(
                    PickupPoint.objects.filter(is_active=True).values("name", "address", "work_hours")
                ),
                "advantages": list(
                    HomeAdvantage.objects.filter(is_published=True).values("id", "title", "text")
                ),
                "menu": list(
                    MenuItem.objects.filter(is_published=True).values("id", "label", "url", "location")
                ),
            }
        )


class FaqListView(APIView):
    def get(self, request):
        items = FaqItem.objects.filter(is_published=True)
        return Response(
            [
                {
                    "id": item.id,
                    "question": item.question,
                    "answer": item.answer,
                    "group": item.group,
                }
                for item in items
            ]
        )


class PageListView(APIView):
    def get(self, request):
        pages = Page.objects.filter(is_published=True)
        return Response(
            [
                {
                    "title": page.title,
                    "slug": page.slug,
                    "show_in_footer": page.show_in_footer,
                }
                for page in pages
            ]
        )


class PageDetailView(APIView):
    def get(self, request, slug):
        page = Page.objects.filter(slug=slug, is_published=True).first()
        if not page:
            return Response({"detail": "Страница не найдена"}, status=404)
        return Response(
            {
                "title": page.title,
                "slug": page.slug,
                "body": page.body,
                "seo_title": page.seo_title or page.title,
                "seo_description": page.seo_description,
            }
        )


class SitemapView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        base = os.getenv("FRONTEND_URL", "http://localhost:3000").rstrip("/")
        urls = [f"{base}/", f"{base}/catalog", f"{base}/search"]
        for category in Category.objects.filter(is_active=True):
            urls.append(f"{base}/catalog/{category.slug}")
        for product in Product.objects.filter(is_active=True):
            urls.append(f"{base}/product/{product.slug}")
        for page in Page.objects.filter(is_published=True):
            urls.append(f"{base}/page/{page.slug}")
        xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        for url in urls:
            xml.append(f"<url><loc>{url}</loc></url>")
        xml.append("</urlset>")
        return HttpResponse("\n".join(xml), content_type="application/xml")


class RobotsView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        body = "User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /api/\nSitemap: /sitemap.xml\n"
        return HttpResponse(body, content_type="text/plain")
