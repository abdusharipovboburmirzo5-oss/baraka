from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers

from .models import Offer


class OfferSerializer(serializers.ModelSerializer):
    donor_name = serializers.CharField(source="donor.username", read_only=True)
    category_label = serializers.CharField(source="get_category_display", read_only=True)
    state = serializers.SerializerMethodField()
    is_mine = serializers.SerializerMethodField()
    reserved_by_me = serializers.SerializerMethodField()

    class Meta:
        model = Offer
        fields = [
            "id", "title", "description", "category", "category_label", "portions",
            "city", "address", "contact", "pickup_from", "pickup_until",
            "status", "state", "donor_name", "is_mine", "reserved_by_me", "created_at",
        ]
        read_only_fields = ["status", "created_at"]

    def _user(self):
        request = self.context.get("request")
        return request.user if request and request.user.is_authenticated else None

    def get_state(self, obj):
        return "expired" if obj.is_expired else obj.status

    def get_is_mine(self, obj):
        user = self._user()
        return bool(user and obj.donor_id == user.id)

    def get_reserved_by_me(self, obj):
        user = self._user()
        return bool(user and obj.reserved_by_id == user.id)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Aloqa maʼlumoti faqat egasi va band qilgan odamga koʻrinadi.
        if not (data["is_mine"] or data["reserved_by_me"]):
            data.pop("contact", None)
        return data

    def validate_portions(self, value):
        if value < 1:
            raise serializers.ValidationError("Kamida 1 porsiya boʻlishi kerak.")
        return value

    def validate(self, attrs):
        start = attrs.get("pickup_from", getattr(self.instance, "pickup_from", None))
        end = attrs.get("pickup_until", getattr(self.instance, "pickup_until", None))
        if start and end and end <= start:
            raise serializers.ValidationError(
                {"pickup_until": "Tugash vaqti boshlanish vaqtidan keyin boʻlishi kerak."}
            )
        if self.instance is None and end and end <= timezone.now():
            raise serializers.ValidationError({"pickup_until": "Tugash vaqti oʻtib ketgan."})
        return attrs


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ["username", "password"]

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
