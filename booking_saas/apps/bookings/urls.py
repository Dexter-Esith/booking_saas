from django.urls import path
from .views import (
    CheckAvailabilityView,
    CreateBookingView,
    GetActiveBookingsView,
    CancelBookingView,
)

urlpatterns = [
    path('availability/', CheckAvailabilityView.as_view(), name='check-availability'),
    path('create/', CreateBookingView.as_view(), name='create-booking'),
    path('active/', GetActiveBookingsView.as_view(), name='get-active-bookings'),
    path('<uuid:booking_id>/cancel/', CancelBookingView.as_view(), name='cancel-booking'),
]
