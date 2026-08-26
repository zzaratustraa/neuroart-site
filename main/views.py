from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import DetailView, FormView, ListView, TemplateView

from .forms import BookingForm, ReviewForm
from .models import Appointment, CarouselImage, Direction, Review, Service, Specialist


class HomeView(TemplateView):
    template_name = "main/index.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            specialists=Specialist.objects.filter(is_active=True),
            services=Service.objects.filter(is_active=True).select_related("specialist")[:6],
            reviews=Review.objects.select_related("author")[:6],
            carousel_images=CarouselImage.objects.filter(
                is_active=True,
                placement=CarouselImage.Placement.HOME,
            ),
        )
        return context


class ArtTherapyView(TemplateView):
    template_name = "main/art_therapy.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            carousel_images=CarouselImage.objects.filter(
                is_active=True,
                placement=CarouselImage.Placement.ART_THERAPY,
            ),
            services=Service.objects.filter(
                is_active=True,
                service_type=Direction.ART_THERAPY,
            ).select_related("specialist"),
            specialists=Specialist.objects.filter(
                is_active=True,
                direction=Direction.ART_THERAPY,
            ),
        )
        return context


class ServiceListView(ListView):
    model = Service
    template_name = "main/service_list.html"
    context_object_name = "services"

    def get_queryset(self):
        queryset = Service.objects.filter(is_active=True).select_related("specialist")
        direction = self.request.GET.get("direction")
        if direction in {"neuro", "art"}:
            queryset = queryset.filter(service_type=direction)
        return queryset


class ServiceDetailView(DetailView):
    model = Service
    template_name = "main/service_detail.html"
    context_object_name = "service"
    queryset = Service.objects.filter(is_active=True).select_related("specialist")


class SpecialistListView(ListView):
    model = Specialist
    template_name = "main/specialist_list.html"
    context_object_name = "specialists"
    queryset = Specialist.objects.filter(is_active=True)


class SpecialistDetailView(DetailView):
    model = Specialist
    template_name = "main/specialist_detail.html"
    context_object_name = "specialist"
    queryset = Specialist.objects.filter(is_active=True).prefetch_related("services")


class BookingView(LoginRequiredMixin, FormView):
    template_name = "main/booking.html"
    form_class = BookingForm
    success_url = reverse_lazy("users:profile")

    def get_initial(self):
        initial = super().get_initial()
        service_id = self.request.GET.get("service")
        service = Service.objects.filter(
            pk=service_id if service_id and service_id.isdigit() else None,
            is_active=True,
        ).first()
        if service:
            initial.update(specialist=service.specialist, service=service)
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        service_id = self.request.GET.get("service")
        specialist_id = self.request.GET.get("specialist")
        if service_id and service_id.isdigit():
            service = Service.objects.filter(pk=int(service_id), is_active=True).first()
            specialist_id = service.specialist_id if service else specialist_id
        kwargs["specialist_id"] = specialist_id
        return kwargs

    def form_valid(self, form):
        service = form.cleaned_data["service"]
        appointment_type = form.cleaned_data["appointment_type"]
        try:
            with transaction.atomic():
                Appointment.objects.create(
                    client=self.request.user,
                    service=service,
                    specialist=service.specialist,
                    appointment_date=form.cleaned_data["appointment_date"],
                    appointment_type=appointment_type,
                    price_at_booking=service.price_for_type(appointment_type),
                )
        except IntegrityError:
            form.add_error(
                "appointment_date",
                "Этот слот только что заняли. Пожалуйста, выберите другое время.",
            )
            return self.form_invalid(form)
        messages.success(self.request, "Запись создана и ожидает подтверждения.")
        return super().form_valid(form)


class ReviewListView(ListView):
    model = Review
    template_name = "main/reviews.html"
    context_object_name = "reviews"
    paginate_by = 10
    queryset = Review.objects.select_related("author")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = ReviewForm()
        return context

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"{reverse_lazy('users:login')}?next={request.path}")
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.save()
            messages.success(request, "Спасибо! Ваш отзыв опубликован.")
            return redirect("main:reviews")
        self.object_list = self.get_queryset()
        context = self.get_context_data()
        context["form"] = form
        return self.render_to_response(context)


class ContactView(TemplateView):
    template_name = "main/contacts.html"


def services_api(request):
    specialist_id = request.GET.get("specialist")
    if not specialist_id or not specialist_id.isdigit():
        return JsonResponse({"services": []})
    services = Service.objects.filter(
        specialist_id=int(specialist_id), is_active=True
    ).order_by("order", "name")
    data = [
        {
            "id": item.pk,
            "name": item.name,
            "base_price": str(item.base_price),
            "trial_price": str(
                item.trial_price if item.trial_price is not None else item.base_price
            ),
            "duration": item.duration_minutes,
        }
        for item in services
    ]
    return JsonResponse({"services": data})


@login_required
@require_POST
def cancel_appointment(request, pk):
    appointment = get_object_or_404(
        Appointment, pk=pk, client=request.user, appointment_date__gt=timezone.now()
    )
    if appointment.status == Appointment.Status.CANCELLED:
        messages.info(request, "Эта запись уже отменена.")
    else:
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=("status", "updated_at"))
        messages.success(request, "Запись отменена. Слот снова доступен.")
    return redirect("users:profile")


def bad_request(request, exception):
    return render(request, "400.html", status=400)


def permission_denied(request, exception):
    return render(request, "403.html", status=403)


def page_not_found(request, exception):
    return render(request, "404.html", status=404)


def server_error(request):
    return render(request, "500.html", status=500)


