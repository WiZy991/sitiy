from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Banner


class BannerListView(APIView):
    def get(self, request):
        banners = [banner for banner in Banner.objects.all() if banner.is_visible_now()]
        data = [
            {
                "id": banner.id,
                "title": banner.title,
                "kicker": banner.kicker,
                "subtitle": banner.subtitle,
                "image": banner.image.url if banner.image else "",
                "link": banner.link,
                "button_text": banner.button_text,
                "theme": banner.theme,
                "bg_color": banner.bg_color,
            }
            for banner in banners
        ]
        return Response(data)
