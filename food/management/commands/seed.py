from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from food.models import Offer


class Command(BaseCommand):
    help = "Demo maʼlumotlar yaratadi (foydalanuvchi: demo / demo12345)"

    def handle(self, *args, **options):
        if Offer.objects.exists():
            self.stdout.write("Maʼlumotlar allaqachon bor, oʻtkazib yuborildi.")
            return

        demo, _ = User.objects.get_or_create(username="demo")
        demo.set_password("demo12345")
        demo.save()
        chef, _ = User.objects.get_or_create(username="oshxona_navoiy")
        bakery, _ = User.objects.get_or_create(username="tandir_nonvoyxona")
        now = timezone.now()
        h = lambda x: now + timedelta(hours=x)

        rows = [
            (bakery, "Issiq tandir non", "bread", 40, "Toshkent", "Chilonzor, 7-kvartal, Navroʻz koʻchasi 12", "+998 90 123 45 67", -1, 2),
            (chef, "Palov (kechki ortgan qismi)", "meal", 25, "Toshkent", "Mirzo Ulugʻbek tumani, Buyuk Ipak Yoʻli 45", "@navoiy_oshxona", 0, 4),
            (bakery, "Samsa va non patir", "bread", 30, "Samarqand", "Registon koʻchasi 3", "+998 93 555 11 22", 0, 6),
            (chef, "Mavsumiy sabzavotlar savati", "produce", 15, "Buxoro", "Markaziy bozor, 2-qator", "+998 97 222 33 44", 1, 8),
            (demo, "Qatiq va suzma", "dairy", 12, "Toshkent", "Yunusobod, 4-mavze", "@demo_user", 0, 3),
        ]
        for donor, title, cat, portions, city, addr, contact, start, end in rows:
            Offer.objects.create(
                donor=donor, title=title, category=cat, portions=portions, city=city,
                address=addr, contact=contact, pickup_from=h(start), pickup_until=h(end),
                description="Bugun ortib qoldi, tashlab yuborishdan koʻra kerakli odamga yetsin.",
            )

        # Statistikani koʻrsatish uchun avval olib ketilgan eʼlonlar
        for portions in (60, 120, 85, 200, 150, 95):
            Offer.objects.create(
                donor=chef, reserved_by=demo, title="Olib ketilgan ovqat", category="meal",
                portions=portions, city="Toshkent", address="-", pickup_from=h(-30),
                pickup_until=h(-24), status=Offer.Status.COLLECTED,
            )
        self.stdout.write(self.style.SUCCESS("Tayyor. Kirish: demo / demo12345"))
