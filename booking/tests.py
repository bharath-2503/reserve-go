from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from django.test import Client, TransactionTestCase
from django.utils.timezone import localdate
from django.db import connections
from django.contrib.auth import get_user_model
from .models import Booking, Service
from .urls import reserve


class BookingTests(TransactionTestCase):
    fixtures = ["catalog"]

    def setUp(self):
        self.user = get_user_model().objects.create_user("customer")
        self.client.force_login(self.user)
        self.day = localdate() + timedelta(days=2)
        self.payload = dict(
            action="reserve",
            id=1,
            date=str(self.day),
            until=str(self.day + timedelta(days=2)),
            price=4200,
        )

    def post(self, **kwargs):
        return self.client.post(
            "/api/state", self.payload | kwargs, content_type="application/json"
        )

    def test_overlap_and_cancellation(self):
        self.assertEqual(self.post().json()["bookings"][0]["total"], 8400)
        self.assertEqual(
            self.post(date=str(self.day + timedelta(days=1))).status_code, 409
        )
        pk = Booking.objects.get().id
        self.client.force_login(get_user_model().objects.create_user("other"))
        self.assertEqual(self.post(action="cancel", id=pk).status_code, 404)
        self.client.force_login(self.user)
        self.assertEqual(self.post(action="cancel", id=pk).status_code, 200)
        self.assertEqual(self.post().status_code, 200)

    def test_slots(self):
        for hour, status in [(8, 400), (9, 200), (9, 409), (10, 200)]:
            self.assertEqual(self.post(id=2, price=450, hour=hour).status_code, status)
        self.assertEqual(self.post(id=3, guests=301, price=45000).status_code, 400)
        self.assertEqual(self.post(id=3, guests=100, price=45000).status_code, 200)
        self.assertEqual(self.post(id=3, price=45000).status_code, 409)

    def test_auth(self):
        self.client.logout()
        self.assertEqual(self.post().status_code, 401)
        self.assertEqual(
            Client(enforce_csrf_checks=True).post("/api/state").status_code, 403
        )
        form = dict(email="person@example.com", password="Example-User-28374")
        self.assertEqual(
            self.post(action="register", confirm=form["password"], **form).status_code,
            200,
        )
        self.client.logout()
        self.assertEqual(self.post(action="login", **form).status_code, 200)
        self.assertEqual(self.client.get("/admin/").status_code, 302)

    def test_admin(self):
        self.post()
        self.user.is_staff = self.user.is_superuser = True
        self.user.save()
        self.assertEqual(
            self.client.get("/admin/booking/service/add/").status_code, 200
        )
        for action, status in [("confirm", "confirmed"), ("cancel", "cancelled")]:
            self.client.post(
                "/admin/booking/booking/",
                {"action": action, "_selected_action": Booking.objects.get().pk},
            )
            self.assertEqual(Booking.objects.get().status, status)

    def test_simultaneous_requests(self):
        barrier = Barrier(2)

        def request_slot(i):
            try:
                barrier.wait()
                response = reserve(self.user, self.payload)
                return 200 if response is None else response.status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(request_slot, range(2))), [200, 409])

    def test_admin_catalog_changes_reach_customer(self):
        self.user.is_staff = self.user.is_superuser = True
        self.user.save()
        customer = Client()
        base = "/admin/booking/service/"
        fields = dict(name="Lake Hall", kind="hall", area="Chennai",
                      description="Private venue", image="/images/hall.jpg",
                      price=20000, capacity=80, active="on", _save="Save")
        self.assertEqual(self.client.post(base + "add/", fields).status_code, 302)
        pk = Service.objects.get(name="Lake Hall").pk

        def catalog():
            return {s["id"]: s["price"] for s in customer.get("/api/state").json()["services"]}

        self.assertEqual(catalog()[pk], 20000)
        self.client.post(f"{base}{pk}/change/", fields | {"price": 22500})
        self.assertEqual(catalog()[pk], 22500)
        self.client.post(f"{base}{pk}/delete/", {"post": "yes"})
        self.assertNotIn(pk, catalog())
