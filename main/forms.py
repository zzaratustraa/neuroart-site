from django import forms
from django.utils import timezone

from .models import (
    Appointment,
    Review,
    Service,
    Specialist,
)


class BookingForm(forms.Form):
    specialist = forms.ModelChoiceField(
        label="Специалист",
        queryset=Specialist.objects.none(),
        empty_label="Выберите специалиста",
    )

    service = forms.ModelChoiceField(
        label="Услуга",
        queryset=Service.objects.none(),
        empty_label=(
            "Сначала выберите специалиста"
        ),
    )

    appointment_type = forms.ChoiceField(
        label="Тип встречи",
        choices=(
            Appointment
            .AppointmentType
            .choices
        ),
        widget=forms.RadioSelect,
    )

    appointment_date = forms.DateTimeField(
        label="Дата и время",
        input_formats=(
            "%Y-%m-%dT%H:%M",
        ),
        widget=forms.DateTimeInput(
            attrs={
                "type": "datetime-local",
                "step": "900",
            },
            format="%Y-%m-%dT%H:%M",
        ),
    )

    def __init__(
        self,
        *args,
        specialist_id=None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self.fields[
            "specialist"
        ].queryset = Specialist.objects.filter(
            is_active=True
        )

        selected_id = specialist_id

        if self.is_bound:
            selected_id = self.data.get(
                "specialist"
            )

        try:
            selected_id = (
                int(selected_id)
                if selected_id
                else None
            )
        except (TypeError, ValueError):
            selected_id = None

        if selected_id:
            self.fields[
                "service"
            ].queryset = Service.objects.filter(
                specialist_id=selected_id,
                is_active=True,
            ).select_related(
                "specialist"
            )

        minimum_date = (
            timezone.localtime()
            .strftime("%Y-%m-%dT%H:%M")
        )

        self.fields[
            "appointment_date"
        ].widget.attrs["min"] = minimum_date

    def clean_appointment_date(self):
        appointment_date = self.cleaned_data[
            "appointment_date"
        ]

        if appointment_date <= timezone.now():
            raise forms.ValidationError(
                "Выберите дату и время в будущем."
            )

        return appointment_date

    def clean(self):
        cleaned_data = super().clean()

        specialist = cleaned_data.get(
            "specialist"
        )

        service = cleaned_data.get(
            "service"
        )

        appointment_date = cleaned_data.get(
            "appointment_date"
        )

        if (
            specialist
            and service
            and service.specialist_id
            != specialist.pk
        ):
            self.add_error(
                "service",
                (
                    "Эта услуга не принадлежит "
                    "выбранному специалисту."
                ),
            )

        if specialist and appointment_date:
            busy = Appointment.objects.filter(
                specialist=specialist,
                appointment_date=appointment_date,
                status__in=(
                    Appointment.Status.PENDING,
                    Appointment.Status.CONFIRMED,
                ),
            ).exists()

            if busy:
                self.add_error(
                    "appointment_date",
                    (
                        "Это время уже занято. "
                        "Выберите другое."
                    ),
                )

        return cleaned_data


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review

        fields = (
            "rating",
            "text",
        )

        widgets = {
            "rating": forms.RadioSelect(
                choices=(
                    (5, "5"),
                    (4, "4"),
                    (3, "3"),
                    (2, "2"),
                    (1, "1"),
                )
            ),

            "text": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": (
                        "Расскажите о вашем опыте"
                    ),
                }
            ),
        }




from django.contrib import messages
from django.contrib.auth.decorators import (
    login_required,
)
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
)
from django.db import (
    IntegrityError,
    transaction,
)
from django.http import JsonResponse
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import (
    require_POST,
)
from django.views.generic import (
    DetailView,
    FormView,
    ListView,
    TemplateView,
)

from .forms import BookingForm, ReviewForm
from .models import (
    Appointment,
    CarouselImage,
    Review,
    Service,
    Specialist,
)


class HomeView(TemplateView):
    template_name = "main/index.html"

    def get_context_data(
        self,
        **kwargs,
    ):
        context = super().get_context_data(
            **kwargs
        )

        context.update(
            specialists=(
                Specialist.objects.filter(
                    is_active=True
                )
            ),

            services=(
                Service.objects.filter(
                    is_active=True
                )
                .select_related("specialist")[:6]
            ),

            reviews=(
                Review.objects
                .select_related("author")[:6]
            ),

            carousel_images=(
                CarouselImage.objects.filter(
                    is_active=True
                )
            ),
        )

        return context


class ServiceListView(ListView):
    model = Service
    template_name = "main/service_list.html"
    context_object_name = "services"

    def get_queryset(self):
        queryset = (
            Service.objects
            .filter(is_active=True)
            .select_related("specialist")
        )

        direction = self.request.GET.get(
            "direction"
        )

        if direction in {"neuro", "art"}:
            queryset = queryset.filter(
                service_type=direction
            )

        return queryset


class ServiceDetailView(DetailView):
    model = Service
    template_name = "main/service_detail.html"
    context_object_name = "service"

    queryset = (
        Service.objects
        .filter(is_active=True)
        .select_related("specialist")
    )


class SpecialistListView(ListView):
    model = Specialist
    template_name = "main/specialist_list.html"
    context_object_name = "specialists"

    queryset = Specialist.objects.filter(
        is_active=True
    )


class SpecialistDetailView(DetailView):
    model = Specialist
    template_name = (
        "main/specialist_detail.html"
    )
    context_object_name = "specialist"

    queryset = (
        Specialist.objects
        .filter(is_active=True)
        .prefetch_related("services")
    )


class BookingView(
    LoginRequiredMixin,
    FormView,
):
    template_name = "main/booking.html"
    form_class = BookingForm

    success_url = reverse_lazy(
        "users:profile"
    )

    def get_initial(self):
        initial = super().get_initial()

        service_id = self.request.GET.get(
            "service"
        )

        service = Service.objects.filter(
            pk=(
                service_id
                if service_id
                and service_id.isdigit()
                else None
            ),
            is_active=True,
        ).first()

        if service:
            initial.update(
                specialist=service.specialist,
                service=service,
            )

        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()

        service_id = self.request.GET.get(
            "service"
        )

        specialist_id = self.request.GET.get(
            "specialist"
        )

        if (
            service_id
            and service_id.isdigit()
        ):
            service = Service.objects.filter(
                pk=int(service_id),
                is_active=True,
            ).first()

            if service:
                specialist_id = (
                    service.specialist_id
                )

        kwargs["specialist_id"] = (
            specialist_id
        )

        return kwargs

    def form_valid(self, form):
        service = form.cleaned_data[
            "service"
        ]

        appointment_type = (
            form.cleaned_data[
                "appointment_type"
            ]
        )

        try:
            with transaction.atomic():
                Appointment.objects.create(
                    client=self.request.user,

                    service=service,

                    specialist=(
                        service.specialist
                    ),

                    appointment_date=(
                        form.cleaned_data[
                            "appointment_date"
                        ]
                    ),

                    appointment_type=(
                        appointment_type
                    ),

                    price_at_booking=(
                        service.price_for_type(
                            appointment_type
                        )
                    ),
                )

        except IntegrityError:
            form.add_error(
                "appointment_date",
                (
                    "Этот слот только что заняли. "
                    "Пожалуйста, выберите "
                    "другое время."
                ),
            )

            return self.form_invalid(form)

        messages.success(
            self.request,
            (
                "Запись создана и ожидает "
                "подтверждения."
            ),
        )

        return super().form_valid(form)


class ReviewListView(ListView):
    model = Review
    template_name = "main/reviews.html"
    context_object_name = "reviews"
    paginate_by = 10

    queryset = (
        Review.objects
        .select_related("author")
    )

    def get_context_data(
        self,
        **kwargs,
    ):
        context = super().get_context_data(
            **kwargs
        )

        context["form"] = ReviewForm()

        return context

    def post(
        self,
        request,
        *args,
        **kwargs,
    ):
        if not request.user.is_authenticated:
            login_url = reverse_lazy(
                "users:login"
            )

            return redirect(
                f"{login_url}?next={request.path}"
            )

        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.save()

            messages.success(
                request,
                (
                    "Спасибо! Ваш отзыв "
                    "опубликован."
                ),
            )

            return redirect("main:reviews")

        self.object_list = self.get_queryset()

        context = self.get_context_data()
        context["form"] = form

        return self.render_to_response(
            context
        )


class ContactView(TemplateView):
    template_name = "main/contacts.html"


def services_api(request):
    specialist_id = request.GET.get(
        "specialist"
    )

    if (
        not specialist_id
        or not specialist_id.isdigit()
    ):
        return JsonResponse(
            {"services": []}
        )

    services = Service.objects.filter(
        specialist_id=int(specialist_id),
        is_active=True,
    ).order_by(
        "order",
        "name",
    )

    data = []

    for service in services:
        if service.trial_price is not None:
            trial_price = service.trial_price
        else:
            trial_price = service.base_price

        data.append(
            {
                "id": service.pk,
                "name": service.name,
                "base_price": str(
                    service.base_price
                ),
                "trial_price": str(
                    trial_price
                ),
                "duration": (
                    service.duration_minutes
                ),
            }
        )

    return JsonResponse(
        {"services": data}
    )


@login_required
@require_POST
def cancel_appointment(request, pk):
    appointment = get_object_or_404(
        Appointment,

        pk=pk,

        client=request.user,

        appointment_date__gt=(
            timezone.now()
        ),
    )

    if (
        appointment.status
        == Appointment.Status.CANCELLED
    ):
        messages.info(
            request,
            "Эта запись уже отменена.",
        )

    else:
        appointment.status = (
            Appointment.Status.CANCELLED
        )

        appointment.save(
            update_fields=(
                "status",
                "updated_at",
            )
        )

        messages.success(
            request,
            (
                "Запись отменена. "
                "Слот снова доступен."
            ),
        )

    return redirect(
        "users:profile"
    )


def bad_request(request, exception):
    return render(
        request,
        "400.html",
        status=400,
    )


def permission_denied(
    request,
    exception,
):
    return render(
        request,
        "403.html",
        status=403,
    )


def page_not_found(
    request,
    exception,
):
    return render(
        request,
        "404.html",
        status=404,
    )


def server_error(request):
    return render(
        request,
        "500.html",
        status=500,
    )

