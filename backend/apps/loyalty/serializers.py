from rest_framework import serializers

from .models import LoyaltyAccount, LoyaltyTransaction


class LoyaltyTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoyaltyTransaction
        fields = [
            "transaction_type",
            "points",
            "description",
            "order_reference",
            "created_at",
        ]


class LoyaltyAccountSerializer(serializers.ModelSerializer):
    transactions = serializers.SerializerMethodField()

    class Meta:
        model = LoyaltyAccount
        fields = [
            "points_balance",
            "lifetime_points_earned",
            "transactions",
        ]

    def get_transactions(self, obj):
        transactions = obj.transactions.all()[:20]

        return LoyaltyTransactionSerializer(
            transactions,
            many=True,
        ).data