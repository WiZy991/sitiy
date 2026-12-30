from rest_framework.response import Response
from rest_framework.views import APIView


class PaymentWebhookView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        return Response({"detail": "Онлайн-оплата на сайте недоступна"}, status=404)


class MockPayView(APIView):
    def post(self, request):
        return Response({"detail": "Онлайн-оплата на сайте недоступна"}, status=404)
