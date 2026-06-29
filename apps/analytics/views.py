from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Q
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView

from apps.destinations.models import Destination
from apps.events.models import Event
from apps.experiences.models import Experience
from apps.places.models import Place, PlaceContactClick
from apps.routes.models import Route
from apps.submissions.models import BusinessSubmission


@method_decorator(staff_member_required, name="dispatch")
class AnalyticsDashboardView(TemplateView):
    template_name = "analytics/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["seo_title"] = "Analítica de Ítaca"
        context["seo_description"] = "Resumen administrativo del estado del portal Ítaca."
        context["summary_cards"] = _get_summary_cards()
        context["destination_metrics"] = _get_destination_metrics()
        context["click_type_metrics"] = _get_click_type_metrics()
        context["top_places"] = _get_top_places()
        context["recent_submissions"] = _get_recent_submissions()
        return context


def _get_summary_cards():
    return [
        {
            "label": "Destinos activos",
            "value": Destination.objects.filter(is_active=True).count(),
        },
        {
            "label": "Lugares activos",
            "value": Place.objects.filter(is_active=True, destination__is_active=True).count(),
        },
        {
            "label": "Eventos activos",
            "value": Event.objects.filter(is_active=True, destination__is_active=True).count(),
        },
        {
            "label": "Rutas activas",
            "value": Route.objects.filter(is_active=True, destination__is_active=True).count(),
        },
        {
            "label": "Experiencias activas",
            "value": Experience.objects.filter(
                is_active=True,
                destination__is_active=True,
            ).count(),
        },
        {
            "label": "Solicitudes recibidas",
            "value": BusinessSubmission.objects.count(),
        },
        {
            "label": "Solicitudes pendientes",
            "value": BusinessSubmission.objects.filter(
                status=BusinessSubmission.Status.PENDING,
            ).count(),
        },
        {
            "label": "Solicitudes convertidas",
            "value": BusinessSubmission.objects.filter(
                status=BusinessSubmission.Status.CONVERTED,
            ).count(),
        },
        {
            "label": "Clics de contacto totales",
            "value": PlaceContactClick.objects.count(),
        },
    ]


def _get_destination_metrics():
    return Destination.objects.filter(is_active=True).annotate(
        active_places_count=Count(
            "places",
            filter=Q(places__is_active=True),
            distinct=True,
        ),
        active_events_count=Count(
            "events",
            filter=Q(events__is_active=True),
            distinct=True,
        ),
        active_routes_count=Count(
            "routes",
            filter=Q(routes__is_active=True),
            distinct=True,
        ),
        active_experiences_count=Count(
            "experiences",
            filter=Q(experiences__is_active=True),
            distinct=True,
        ),
        contact_clicks_count=Count("place_contact_clicks", distinct=True),
        submissions_count=Count("business_submissions", distinct=True),
    ).order_by("name")


def _get_click_type_metrics():
    click_type_labels = dict(PlaceContactClick.ClickType.choices)
    rows = (
        PlaceContactClick.objects.values("click_type")
        .annotate(total=Count("id"))
        .order_by("-total", "click_type")
    )
    return [
        {
            "click_type": row["click_type"],
            "label": click_type_labels.get(row["click_type"], row["click_type"]),
            "total": row["total"],
        }
        for row in rows
    ]


def _get_top_places():
    places = (
        Place.objects.filter(is_active=True, destination__is_active=True)
        .select_related("destination", "category")
        .annotate(
            total_clicks=Count("contact_clicks", distinct=True),
            whatsapp_clicks=Count(
                "contact_clicks",
                filter=Q(contact_clicks__click_type=PlaceContactClick.ClickType.WHATSAPP),
                distinct=True,
            ),
            map_clicks=Count(
                "contact_clicks",
                filter=Q(contact_clicks__click_type=PlaceContactClick.ClickType.MAP),
                distinct=True,
            ),
            phone_clicks=Count(
                "contact_clicks",
                filter=Q(contact_clicks__click_type=PlaceContactClick.ClickType.PHONE),
                distinct=True,
            ),
            website_clicks=Count(
                "contact_clicks",
                filter=Q(contact_clicks__click_type=PlaceContactClick.ClickType.WEBSITE),
                distinct=True,
            ),
            instagram_clicks=Count(
                "contact_clicks",
                filter=Q(contact_clicks__click_type=PlaceContactClick.ClickType.INSTAGRAM),
                distinct=True,
            ),
            facebook_clicks=Count(
                "contact_clicks",
                filter=Q(contact_clicks__click_type=PlaceContactClick.ClickType.FACEBOOK),
                distinct=True,
            ),
        )
        .filter(total_clicks__gt=0)
        .order_by("-total_clicks", "name")[:10]
    )

    return [
        {
            "place": place,
            "public_url": place.get_absolute_url(),
            "admin_url": reverse("admin:places_place_change", args=[place.pk]),
            "total_clicks": place.total_clicks,
            "whatsapp_clicks": place.whatsapp_clicks,
            "map_clicks": place.map_clicks,
            "phone_clicks": place.phone_clicks,
            "website_clicks": place.website_clicks,
            "instagram_clicks": place.instagram_clicks,
            "facebook_clicks": place.facebook_clicks,
        }
        for place in places
    ]


def _get_recent_submissions():
    submissions = BusinessSubmission.objects.select_related(
        "destination",
        "converted_place",
    ).order_by("-created_at")[:10]
    status_labels = dict(BusinessSubmission.Status.choices)
    type_labels = dict(BusinessSubmission.SubmissionType.choices)

    return [
        {
            "submission": submission,
            "submission_type_label": type_labels.get(
                submission.submission_type,
                submission.submission_type,
            ),
            "status_label": status_labels.get(submission.status, submission.status),
            "status_class": _get_submission_status_class(submission.status),
            "contact_summary": _get_submission_contact_summary(submission),
        }
        for submission in submissions
    ]


def _get_submission_status_class(status):
    if status == BusinessSubmission.Status.CONVERTED:
        return "bg-forest text-white"
    if status == BusinessSubmission.Status.PENDING:
        return "bg-sun text-water"
    if status == BusinessSubmission.Status.REJECTED:
        return "bg-red-100 text-red-800"
    if status == BusinessSubmission.Status.APPROVED:
        return "bg-sand text-water"
    return "bg-water/10 text-water"


def _get_submission_contact_summary(submission):
    channels = []
    if submission.whatsapp_number:
        channels.append("WhatsApp")
    if submission.phone:
        channels.append("Teléfono")
    if submission.email:
        channels.append("Correo")

    if channels:
        return f"{submission.contact_person} · {', '.join(channels)}"

    return submission.contact_person
