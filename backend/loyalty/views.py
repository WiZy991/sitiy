from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import BonusTransaction, LoyaltySettings


class LoyaltyInfoView(APIView):
    def get(self, request):
        settings = LoyaltySettings.load()
        payload = {
            "is_enabled": settings.is_enabled,
            "cashback_percent": settings.cashback_percent,
            "max_spend_percent": settings.max_spend_percent,
            "bonus_balance": request.user.bonus_balance if request.user.is_authenticated else 0,
            "history": [],
        }
        if request.user.is_authenticated:
            payload["history"] = list(
                BonusTransaction.objects.filter(user=request.user).values(
                    "kind", "amount", "comment", "created_at"
                )[:50]
            )
        return Response(payload)
