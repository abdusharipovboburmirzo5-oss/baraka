from django.db import transaction
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import filters, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Offer
from .permissions import IsDonorOrReadOnly
from .serializers import OfferSerializer, RegisterSerializer

# Taxminiy hisob: 1 porsiya ≈ 0,4 kg ovqat, 1 kg isrof ovqat ≈ 2,5 kg CO₂ ekvivalenti.
CO2_KG_PER_PORTION = 1.0


class OfferViewSet(viewsets.ModelViewSet):
    """
    E'lonlar: roʻyxat, yaratish, tahrirlash, band qilish, olib ketilganini belgilash.

    Filtrlar: ?category=bread  ?city=Toshkent  ?status=reserved  ?mine=1  ?search=non
    """

    serializer_class = OfferSerializer
    permission_classes = [IsDonorOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "description", "address", "city"]
    ordering_fields = ["pickup_until", "created_at", "portions"]

    def get_permissions(self):
        if self.action in ("claim", "release", "collect"):
            return [IsAuthenticated()]
        if self.action == "create":
            return [IsAuthenticated()]
        return [p() for p in self.permission_classes]

    def get_queryset(self):
        qs = Offer.objects.select_related("donor", "reserved_by")
        params = self.request.query_params
        user = self.request.user

        if category := params.get("category"):
            qs = qs.filter(category=category)
        if city := params.get("city"):
            qs = qs.filter(city__iexact=city)

        if params.get("mine") == "1" and user.is_authenticated:
            qs = qs.filter(Q(donor=user) | Q(reserved_by=user)).order_by("-created_at")
        elif status_param := params.get("status"):
            qs = qs.filter(status=status_param)
        elif self.action == "list":
            qs = qs.filter(status=Offer.Status.AVAILABLE, pickup_until__gt=timezone.now())
        return qs

    def perform_create(self, serializer):
        serializer.save(donor=self.request.user)

    def destroy(self, request, *args, **kwargs):
        offer = self.get_object()
        if offer.status == Offer.Status.RESERVED:
            return Response(
                {"detail": "Band qilingan eʼlonni oʻchirib boʻlmaydi."},
                status=status.HTTP_409_CONFLICT,
            )
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def claim(self, request, pk=None):
        """Eʼlonni band qilish."""
        with transaction.atomic():
            offer = get_object_or_404(Offer.objects.select_for_update(), pk=pk)
            if offer.donor_id == request.user.id:
                return Response(
                    {"detail": "Oʻz eʼloningizni band qila olmaysiz."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if offer.status != Offer.Status.AVAILABLE or offer.is_expired:
                return Response(
                    {"detail": "Afsuski, bu ovqat endi mavjud emas."},
                    status=status.HTTP_409_CONFLICT,
                )
            offer.status = Offer.Status.RESERVED
            offer.reserved_by = request.user
            offer.save(update_fields=["status", "reserved_by"])
        return Response(self.get_serializer(offer).data)

    @action(detail=True, methods=["post"])
    def release(self, request, pk=None):
        """Bandni bekor qilish (band qilgan kishi yoki eʼlon egasi)."""
        offer = get_object_or_404(Offer, pk=pk)
        if request.user.id not in (offer.reserved_by_id, offer.donor_id):
            return Response(status=status.HTTP_403_FORBIDDEN)
        if offer.status != Offer.Status.RESERVED:
            return Response(
                {"detail": "Bu eʼlon band qilinmagan."}, status=status.HTTP_409_CONFLICT
            )
        offer.status = Offer.Status.AVAILABLE
        offer.reserved_by = None
        offer.save(update_fields=["status", "reserved_by"])
        return Response(self.get_serializer(offer).data)

    @action(detail=True, methods=["post"])
    def collect(self, request, pk=None):
        """Ovqat olib ketilganini tasdiqlash (faqat eʼlon egasi)."""
        offer = get_object_or_404(Offer, pk=pk)
        if offer.donor_id != request.user.id:
            return Response(status=status.HTTP_403_FORBIDDEN)
        if offer.status != Offer.Status.RESERVED:
            return Response(
                {"detail": "Avval eʼlon band qilinishi kerak."}, status=status.HTTP_409_CONFLICT
            )
        offer.status = Offer.Status.COLLECTED
        offer.save(update_fields=["status"])
        return Response(self.get_serializer(offer).data)


class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {"token": token.key, "username": user.username}, status=status.HTTP_201_CREATED
        )


class LoginView(ObtainAuthToken):
    authentication_classes = []

    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "username": user.username})


class StatsView(APIView):
    """Platforma taʼsiri: nechta porsiya isrofdan qutqarildi."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        saved = (
            Offer.objects.filter(status=Offer.Status.COLLECTED).aggregate(s=Sum("portions"))["s"] or 0
        )
        active = Offer.objects.filter(
            status=Offer.Status.AVAILABLE, pickup_until__gt=timezone.now()
        ).aggregate(n=Count("id"), p=Sum("portions"))
        return Response(
            {
                "meals_saved": saved,
                "co2_kg_avoided": round(saved * CO2_KG_PER_PORTION),
                "active_offers": active["n"] or 0,
                "portions_available": active["p"] or 0,
                "donors": Offer.objects.values("donor").distinct().count(),
            }
        )
