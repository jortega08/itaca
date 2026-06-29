from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import View
from django.views.generic import TemplateView

from apps.core.seo import absolute_url, build_seo_context, website_reference
from apps.destinations.models import Destination

from .forms import BusinessSubmissionForm
from .models import BusinessSubmission


class BusinessSubmissionCreateView(View):
    template_name = "submissions/business_submission_form.html"

    def get(self, request):
        form = BusinessSubmissionForm()
        return render(
            request,
            self.template_name,
            self._get_context(request, form=form, destination=None),
        )

    def post(self, request):
        form = BusinessSubmissionForm(request.POST)
        if form.is_valid():
            self._save_submission(form, request)
            return redirect("submissions:business_submission_success")

        return render(
            request,
            self.template_name,
            self._get_context(request, form=form, destination=None),
        )

    def _save_submission(self, form, request, destination=None):
        submission = form.save(commit=False)
        if destination is not None:
            submission.destination = destination
        submission.status = BusinessSubmission.Status.PENDING
        submission.source_url = request.build_absolute_uri()
        submission.ip_address = get_client_ip(request)
        submission.user_agent = request.META.get("HTTP_USER_AGENT", "")
        submission.save()
        return submission

    def _get_context(self, request, *, form, destination):
        canonical_path = (
            reverse(
                "submissions:destination_business_submission_create",
                kwargs={"destination_slug": destination.slug},
            )
            if destination
            else reverse("submissions:business_submission_create")
        )
        title = "Registrar negocio — Ítaca"
        description = (
            "Solicita la inclusión de un negocio, lugar, experiencia o servicio turístico "
            "en Ítaca para que pueda ser revisado y publicado en la plataforma."
        )
        canonical_url = absolute_url(request, canonical_path)
        context = {
            "form": form,
            "destination": destination,
        }
        context.update(
            build_seo_context(
                request,
                title=title,
                description=description,
                path=canonical_path,
                seo_type="website",
                schema={
                    "@context": "https://schema.org",
                    "@type": "WebPage",
                    "name": title,
                    "description": description,
                    "url": canonical_url,
                    "isPartOf": website_reference(request),
                },
            )
        )
        return context


class DestinationBusinessSubmissionCreateView(BusinessSubmissionCreateView):
    def get(self, request, destination_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        form = BusinessSubmissionForm(fixed_destination=destination)
        return render(
            request,
            self.template_name,
            self._get_context(request, form=form, destination=destination),
        )

    def post(self, request, destination_slug):
        destination = get_object_or_404(
            Destination,
            slug=destination_slug,
            is_active=True,
        )
        form = BusinessSubmissionForm(request.POST, fixed_destination=destination)
        if form.is_valid():
            self._save_submission(form, request, destination=destination)
            return redirect("submissions:business_submission_success")

        return render(
            request,
            self.template_name,
            self._get_context(request, form=form, destination=destination),
        )


class BusinessSubmissionSuccessView(TemplateView):
    template_name = "submissions/business_submission_success.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        canonical_path = reverse("submissions:business_submission_success")
        title = "Solicitud recibida — Ítaca"
        description = "Tu solicitud fue recibida por Ítaca y será revisada antes de su publicación."
        context.update(
            build_seo_context(
                self.request,
                title=title,
                description=description,
                path=canonical_path,
                seo_type="website",
                schema={
                    "@context": "https://schema.org",
                    "@type": "WebPage",
                    "name": title,
                    "description": description,
                    "url": absolute_url(self.request, canonical_path),
                    "isPartOf": website_reference(self.request),
                },
            )
        )
        return context


def get_client_ip(request):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR")
