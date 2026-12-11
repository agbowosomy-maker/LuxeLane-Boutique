from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import LoyaltyAccount
from .serializers import LoyaltyAccountSerializer


class LoyaltyAccountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        account, _ = LoyaltyAccount.objects.get_or_create(
            user=request.user
        )

        return Response(
            LoyaltyAccountSerializer(account).data
        )