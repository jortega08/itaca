from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.destinations.models import Destination
from apps.events.models import Event, EventProgramItem
from apps.experiences.models import Experience
from apps.places.models import Place
from apps.routes.models import Route


class StaticViewSitemap(Sitemap):
    changefreq = "weekly"

    static_views = {
        "core:home": {"priority": 1.0},
        "destinations:destination_list": {"priority": 0.9},
        "submissions:business_submission_create": {"priority": 0.5},
    }

    def items(self):
        return list(self.static_views.keys())

    def location(self, item):
        return reverse(item)

    def priority(self, item):
        return self.static_views[item]["priority"]


class DestinationSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Destination.objects.filter(is_active=True).order_by("name")

    def lastmod(self, item):
        return item.updated_at


class DestinationSectionSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.6

    section_routes = (
        "places:place_list",
        "places:place_map",
        "events:event_list",
        "routes:route_list",
        "experiences:experience_list",
        "submissions:destination_business_submission_create",
    )

    def items(self):
        destinations = Destination.objects.filter(is_active=True).order_by("name")
        return [
            (destination, route_name)
            for destination in destinations
            for route_name in self.section_routes
        ]

    def location(self, item):
        destination, route_name = item
        return reverse(route_name, kwargs={"destination_slug": destination.slug})


class PlaceSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return (
            Place.objects.filter(is_active=True, destination__is_active=True)
            .select_related("destination")
            .order_by("destination__name", "name")
        )

    def lastmod(self, item):
        return item.updated_at


class EventSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.7

    def items(self):
        return (
            Event.objects.filter(is_active=True, destination__is_active=True)
            .select_related("destination")
            .order_by("destination__name", "start_date", "title")
        )

    def lastmod(self, item):
        return item.updated_at


class EventProgramItemSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.6

    def items(self):
        return (
            EventProgramItem.objects.filter(
                has_detail_page=True,
                is_active=True,
                event_day__is_active=True,
                event_day__event__is_active=True,
                event_day__event__destination__is_active=True,
            )
            .exclude(slug="")
            .select_related("event_day__event__destination")
            .order_by(
                "event_day__event__destination__name",
                "event_day__date",
                "start_time",
                "title",
            )
        )

    def lastmod(self, item):
        return item.updated_at


class RouteSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.6

    def items(self):
        return (
            Route.objects.filter(is_active=True, destination__is_active=True)
            .select_related("destination")
            .order_by("destination__name", "title")
        )

    def lastmod(self, item):
        return item.updated_at


class ExperienceSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.6

    def items(self):
        return (
            Experience.objects.filter(is_active=True, destination__is_active=True)
            .select_related("destination")
            .order_by("destination__name", "title")
        )

    def lastmod(self, item):
        return item.updated_at


sitemaps = {
    "static": StaticViewSitemap,
    "destinations": DestinationSitemap,
    "destination-sections": DestinationSectionSitemap,
    "places": PlaceSitemap,
    "events": EventSitemap,
    "event-program-items": EventProgramItemSitemap,
    "routes": RouteSitemap,
    "experiences": ExperienceSitemap,
}
