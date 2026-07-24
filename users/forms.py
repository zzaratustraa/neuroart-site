import re

from django import forms
from django.contrib.auth import (
    get_user_model,
)
from django.contrib.auth.forms import (
    UserCreationForm,
)
from django.db import transaction

from .models import Profile


User = get_user_model()


PHONE_RE = re.compile(
    r"^[+\d][\d\s()\-]{6,23}$"
)


class RegistrationForm(
    UserCreationForm
):
    first_name = forms.CharField(
        label="Имя",
        max_length=150,
    )

    email = forms.EmailField(
        label="Email",
    )

    phone = forms.CharField(
        label="Телефон",
        max_length=24,
        widget=forms.TextInput(
            attrs={
                "type": "tel",
                "placeholder": (
                    "+371 20 000 000"
                ),
            }
        ),
    )

    class Meta(
        UserCreationForm.Meta
    ):
        model = User

        fields = (
            "username",
            "first_name",
            "email",
            "phone",
            "password1",
            "password2",
        )

    def clean_email(self):
        email = (
            self.cleaned_data["email"]
            .lower()
        )

        exists = User.objects.filter(
            email__iexact=email
        ).exists()

        if exists:
            raise forms.ValidationError(
                (
                    "Пользователь с таким email "
                    "уже зарегистрирован."
                )
            )

        return email

    def clean_phone(self):
        phone = (
            self.cleaned_data["phone"]
            .strip()
        )

        if not PHONE_RE.match(phone):
            raise forms.ValidationError(
                (
                    "Введите корректный "
                    "номер телефона."
                )
            )

        return phone

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(
            commit=False
        )

        user.first_name = (
            self.cleaned_data["first_name"]
        )

        user.email = (
            self.cleaned_data["email"]
        )

        if commit:
            user.save()

            profile, created = (
                Profile.objects.get_or_create(
                    user=user
                )
            )

            profile.phone = (
                self.cleaned_data["phone"]
            )

            profile.save(
                update_fields=("phone",)
            )

        return user


class UserUpdateForm(
    forms.ModelForm
):
    class Meta:
        model = User

        fields = (
            "first_name",
            "email",
        )

        labels = {
            "first_name": "Имя",
            "email": "Email",
        }

    def clean_email(self):
        email = (
            self.cleaned_data["email"]
            .lower()
        )

        exists = (
            User.objects
            .filter(email__iexact=email)
            .exclude(pk=self.instance.pk)
            .exists()
        )

        if exists:
            raise forms.ValidationError(
                "Этот email уже используется."
            )

        return email


class ProfileUpdateForm(
    forms.ModelForm
):
    class Meta:
        model = Profile
        fields = ("phone",)

    def clean_phone(self):
        phone = (
            self.cleaned_data["phone"]
            .strip()
        )

        if (
            phone
            and not PHONE_RE.match(phone)
        ):
            raise forms.ValidationError(
                (
                    "Введите корректный "
                    "номер телефона."
                )
            )

        return phone

