from django.urls import path

from . import views


app_name = "main"


urlpatterns = [
    path(
        "",
        views.HomeView.as_view(),
        name="home",
    ),

    path(
        "services/",
        views.ServiceListView.as_view(),
        name="services",
    ),

    path(
        "services/<int:pk>/",
        views.ServiceDetailView.as_view(),
        name="service_detail",
    ),

    path(
        "specialists/",
        views.SpecialistListView.as_view(),
        name="specialists",
    ),

    path(
        "specialists/<int:pk>/",
        views.SpecialistDetailView.as_view(),
        name="specialist_detail",
    ),

    path(
        "booking/",
        views.BookingView.as_view(),
        name="booking",
    ),

    path(
        "api/services/",
        views.services_api,
        name="services_api",
    ),

    path(
        "appointments/<int:pk>/cancel/",
        views.cancel_appointment,
        name="cancel_appointment",
    ),

    path(
        "reviews/",
        views.ReviewListView.as_view(),
        name="reviews",
    ),

    path(
        "contacts/",
        views.ContactView.as_view(),
        name="contacts",
    ),
]

path(
    "specialists/",
    views.SpecialistListView.as_view(),
    name="specialists",
),

path(
    "specialists/<int:pk>/",
    views.SpecialistDetailView.as_view(),
    name="specialist_detail",
),
