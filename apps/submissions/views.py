from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import TemplateView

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
            {
                "form": form,
                "destination": None,
            },
        )

    def post(self, request):
        form = BusinessSubmissionForm(request.POST)
        if form.is_valid():
            self._save_submission(form, request)
            return redirect("submissions:business_submission_success")

        return render(
            request,
            self.template_name,
            {
                "form": form,
                "destination": None,
            },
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
            {
                "form": form,
                "destination": destination,
            },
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
            {
                "form": form,
                "destination": destination,
            },
        )


class BusinessSubmissionSuccessView(TemplateView):
    template_name = "submissions/business_submission_success.html"


def get_client_ip(request):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR")
