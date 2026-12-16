from django.contrib import admin
from .models import Offer


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ("title", "city", "portions", "status", "pickup_until", "donor")
    list_filter = ("status", "category", "city")
    search_fields = ("title", "address", "donor__username")
