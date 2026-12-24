import json
from datetime import datetime, date, time, timedelta
from django.contrib import admin
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db import transaction, IntegrityError
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.urls import path
from django.utils import timezone as tz
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from django.views.generic import TemplateView
from .models import Service, Booking


def error(message, status=400):
    return JsonResponse({"error": message}, status=status)


def state(request):
    user = request.user
    items = []
    if user.is_authenticated:
        for b in Booking.objects.filter(customer=user).select_related("service"):
            items.append(
                dict(
                    id=b.id,
                    name=b.service.name,
                    status=b.status,
                    total=b.total,
                    start=tz.localtime(b.start).isoformat(),
                    end=tz.localtime(b.end).isoformat(),
                    guests=b.guests,
                )
            )
    return JsonResponse(
        dict(
            user=user.get_username(),
            staff=user.is_staff,
            csrf=get_token(request),
            services=list(Service.objects.filter(active=True).order_by("id").values()),
            bookings=items,
        )
    )


def reserve(user, data):
    with transaction.atomic():
        # Lock each listing before reading occupancy so simultaneous requests serialize.
        s = Service.objects.select_for_update().get(pk=int(data["id"]), active=True)
        day = date.fromisoformat(data["date"])
        guests = int(data.get("guests", 1))
        if not 1 <= guests <= s.capacity:
            return error("Check the guest limit.")
        hour = int(data["hour"]) if s.kind == "barber" else 0
        if s.kind == "barber" and not 9 <= hour <= 18:
            return error("Choose a slot from 9 AM to 6 PM.")
        start = tz.make_aware(datetime.combine(day, time(hour)))
        units = (
            (date.fromisoformat(data["until"]) - day).days if s.kind == "hotel" else 1
        )
        if (
            not 1 <= units <= 365
            or day < tz.localdate()
            or (s.kind == "barber" and start <= tz.now())
        ):
            return error(
                "Choose an upcoming date and a valid duration of up to 365 nights."
            )
        end = start + (
            timedelta(hours=1) if s.kind == "barber" else timedelta(days=units)
        )
        if (
            Booking.objects.filter(service=s, start__lt=end, end__gt=start)
            .exclude(status="cancelled")
            .exists()
        ):
            return error("Already reserved. Choose another date or time.", 409)
        if int(data["price"]) != s.price:
            return error("Price changed. Refresh before booking.", 409)
        Booking.objects.create(
            customer=user,
            service=s,
            start=start,
            end=end,
            guests=guests,
            total=s.price * units,
        )


@never_cache
@require_http_methods(["GET", "POST"])
def api(request):
    if request.method == "GET":
        return state(request)
    try:
        data = json.loads(request.body)
        action = data["action"]
        if action == "register":
            email = data["email"].lower().strip()
            validate_email(email)
            form = UserCreationForm(
                data={
                    "username": email,
                    "password1": data["password"],
                    "password2": data["confirm"],
                }
            )
            if not form.is_valid():
                return error(next(iter(form.errors.values()))[0])
            user = form.save(commit=False)
            user.email = email
            user.save()
            login(request, user)
        elif action == "login":
            user = authenticate(
                request,
                username=data["email"].strip().lower(),
                password=data["password"],
            )
            if not user:
                return error("Incorrect email or password.", 401)
            login(request, user)
        elif action == "logout":
            logout(request)
        elif not request.user.is_authenticated:
            return error("Please sign in again.", 401)
        elif action == "reserve":
            problem = reserve(request.user, data)
            if problem is not None:
                return problem
        elif action == "cancel":
            if (
                not Booking.objects.filter(
                    pk=int(data["id"]), customer=request.user, end__gt=tz.now()
                )
                .exclude(status="cancelled")
                .update(status="cancelled")
            ):
                return error("This reservation cannot be cancelled.", 404)
        else:
            return error("Unknown action.")
    except (
        KeyError,
        TypeError,
        ValueError,
        AttributeError,
        ValidationError,
        OverflowError,
        Service.DoesNotExist,
    ):
        return error("Check your details and try again.")
    except IntegrityError:
        return error("Record already exists. Refresh and try again.", 409)
    return state(request)


urlpatterns = [
    path("", TemplateView.as_view(template_name="index.html")),
    path("api/state", api),
    path("admin/", admin.site.urls),
]
