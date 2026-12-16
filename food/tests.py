from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Offer


class OfferFlowTests(APITestCase):
    def setUp(self):
        self.donor = User.objects.create_user("donor", password="pass12345!")
        self.taker = User.objects.create_user("taker", password="pass12345!")
        self.other = User.objects.create_user("other", password="pass12345!")
        now = timezone.now()
        self.offer = Offer.objects.create(
            donor=self.donor, title="Non", category="bread", portions=10, city="Toshkent",
            address="Chilonzor", contact="+998901112233",
            pickup_from=now, pickup_until=now + timedelta(hours=3),
        )

    def test_full_flow(self):
        self.client.force_authenticate(self.taker)
        r = self.client.post(f"/api/offers/{self.offer.id}/claim/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["state"], "reserved")
        self.assertIn("contact", r.data)  # band qilgan kishiga koʻrinadi

        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.post(f"/api/offers/{self.offer.id}/claim/").status_code, 409)

        self.client.force_authenticate(self.donor)
        r = self.client.post(f"/api/offers/{self.offer.id}/collect/")
        self.assertEqual(r.data["state"], "collected")
        self.assertEqual(self.client.get("/api/stats/").data["meals_saved"], 10)

    def test_contact_hidden_from_strangers(self):
        self.client.force_authenticate(self.other)
        r = self.client.get(f"/api/offers/{self.offer.id}/")
        self.assertNotIn("contact", r.data)

    def test_cannot_claim_own_offer(self):
        self.client.force_authenticate(self.donor)
        self.assertEqual(self.client.post(f"/api/offers/{self.offer.id}/claim/").status_code, 400)

    def test_anonymous_cannot_create(self):
        r = self.client.post("/api/offers/", {"title": "x"})
        self.assertIn(r.status_code, (401, 403))

    def test_list_hides_expired(self):
        now = timezone.now()
        Offer.objects.create(
            donor=self.donor, title="Eski", portions=1, city="X", address="Y",
            pickup_from=now - timedelta(hours=5), pickup_until=now - timedelta(hours=1),
        )
        titles = [o["title"] for o in self.client.get("/api/offers/").data["results"]]
        self.assertEqual(titles, ["Non"])

    def test_register_and_create(self):
        r = self.client.post("/api/register/", {"username": "yangi", "password": "kuchli-parol-77"})
        self.assertEqual(r.status_code, 201)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + r.data["token"])
        now = timezone.now()
        r = self.client.post("/api/offers/", {
            "title": "Osh", "category": "meal", "portions": 5, "city": "Toshkent",
            "address": "Sergeli", "pickup_from": now.isoformat(),
            "pickup_until": (now + timedelta(hours=2)).isoformat(),
        })
        self.assertEqual(r.status_code, 201)
