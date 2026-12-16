from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import LoginView, OfferViewSet, RegisterView, StatsView

router = DefaultRouter()
router.register("offers", OfferViewSet, basename="offer")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("stats/", StatsView.as_view(), name="stats"),
    path("", include(router.urls)),
]
