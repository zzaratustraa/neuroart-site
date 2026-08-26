from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import (
    login_required,
)
from django.db import transaction
from django.shortcuts import (
    redirect,
    render,
)
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import (
    CreateView,
)

from main.models import Appointment

from .forms import (
    ProfileUpdateForm,
    RegistrationForm,
    UserUpdateForm,
)
from .models import Profile


class RegisterView(CreateView):
    form_class = RegistrationForm

    template_name = (
        "users/register.html"
    )

    success_url = reverse_lazy(
        "users:profile"
    )

    def form_valid(self, form):
        response = super().form_valid(
            form
        )

        login(
            self.request,
            self.object,
        )

        messages.success(
            self.request,
            (
                "Регистрация завершена. "
                "Добро пожаловать!"
            ),
        )

        return response


@login_required
def profile_view(request):
    appointments = (
        Appointment.objects
        .filter(client=request.user)
        .select_related(
            "service",
            "specialist",
        )
        .order_by(
            "-appointment_date"
        )
    )

    current_time = timezone.now()

    context = {
        "future_appointments": (
            appointments.filter(
                appointment_date__gte=(
                    current_time
                )
            )
        ),

        "past_appointments": (
            appointments.filter(
                appointment_date__lt=(
                    current_time
                )
            )
        ),
    }

    return render(
        request,
        "main/profile.html",
        context,
    )


@login_required
@transaction.atomic
def profile_edit(request):
    profile, created = (
        Profile.objects.get_or_create(
            user=request.user
        )
    )

    if request.method == "POST":
        user_form = UserUpdateForm(
            request.POST,
            instance=request.user,
        )

        profile_form = ProfileUpdateForm(
            request.POST,
            instance=profile,
        )

        if (
            user_form.is_valid()
            and profile_form.is_valid()
        ):
            user_form.save()
            profile_form.save()

            messages.success(
                request,
                (
                    "Данные профиля "
                    "обновлены."
                ),
            )

            return redirect(
                "users:profile"
            )

    else:
        user_form = UserUpdateForm(
            instance=request.user
        )

        profile_form = ProfileUpdateForm(
            instance=profile
        )

    context = {
        "user_form": user_form,
        "profile_form": profile_form,
    }

    return render(
        request,
        "main/profile_edit.html",
        context,
    )

