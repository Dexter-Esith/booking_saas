from datetime import datetime, timedelta, date
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from apps.staff.models import Staff, Schedule
from apps.services.models import Service
from .models import Booking
from .serializers import BookingSerializer, CreateBookingSerializer
from .emails import send_booking_confirmation, send_booking_cancellation


class CheckAvailabilityView(APIView):
    """
    Tool 1: check_availability
    GET /api/bookings/availability/?business_id=&service_id=&date=&staff_id=(optional)

    AI ამ endpoint-ს იყენებს როცა კლიენტი კითხულობს:
    "ხვალ რომელ საათებში შეიძლება?"
    "ექვშაბათს აქვს თავისუფალი დრო?"
    """
    def get(self, request):
        business_id = request.query_params.get('business_id')
        service_id = request.query_params.get('service_id')
        date_str = request.query_params.get('date')
        staff_id = request.query_params.get('staff_id')  # optional

        if not all([business_id, service_id, date_str]):
            return Response(
                {'error': 'business_id, service_id და date სავალდებულოა'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            booking_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'date ფორმატი: YYYY-MM-DD (მაგ: 2026-05-20)'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # წარსული თარიღი
        if booking_date < date.today():
            return Response(
                {'error': 'წარსულ თარიღზე ჯავშანი შეუძლებელია'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            service = Service.objects.get(id=service_id, business_id=business_id, is_active=True)
        except Service.DoesNotExist:
            return Response({'error': 'სერვისი ვერ მოიძებნა'}, status=status.HTTP_404_NOT_FOUND)

        weekday = booking_date.weekday()

        # სტაფის ფილტრაცია
        if staff_id:
            staff_qs = Staff.objects.filter(
                id=staff_id, business_id=business_id, is_active=True
            )
        else:
            # ყველა სტაფი რომელიც ამ სერვისს სთავაზობს
            staff_ids = service.staff_services.values_list('staff_id', flat=True)
            staff_qs = Staff.objects.filter(
                id__in=staff_ids, business_id=business_id, is_active=True
            )

        results = []

        for staff_member in staff_qs:
            # ამ დღის განრიგი
            try:
                schedule = Schedule.objects.get(staff=staff_member, weekday=weekday)
            except Schedule.DoesNotExist:
                continue  # ამ სტაფს ეს დღე არ აქვს სამუშაო

            # არსებული ჯავშნები ამ სტაფზე ამ დღეს
            existing = Booking.objects.filter(
                staff=staff_member,
                booking_date=booking_date,
                status=Booking.STATUS_CONFIRMED
            ).values_list('start_time', 'end_time')

            # სლოტების გენერაცია
            slots = []
            current = datetime.combine(booking_date, schedule.start_time)
            work_end = datetime.combine(booking_date, schedule.end_time)
            duration = timedelta(minutes=service.duration)

            while current + duration <= work_end:
                slot_start = current.time()
                slot_end = (current + duration).time()

                # overlap შემოწმება
                is_free = all(
                    not (slot_start < booked_end and slot_end > booked_start)
                    for booked_start, booked_end in existing
                )

                if is_free:
                    slots.append({
                        'start_time': slot_start.strftime('%H:%M'),
                        'end_time': slot_end.strftime('%H:%M'),
                    })

                current += duration

            if slots:
                results.append({
                    'staff_id': str(staff_member.id),
                    'staff_name': staff_member.name,
                    'staff_role': staff_member.role,
                    'available_slots': slots,
                })

        return Response({
            'date': date_str,
            'service_name': service.name,
            'duration_minutes': service.duration,
            'price': str(service.price),
            'available_staff': results,
            'total_slots': sum(len(r['available_slots']) for r in results),
        })


class CreateBookingView(APIView):
    """
    Tool 2: create_booking
    POST /api/bookings/create/

    AI ამ endpoint-ს იყენებს როცა კლიენტი ადასტურებს:
    "კი, დამიჯავშნე ხვალ 14:00-ზე"
    """
    def post(self, request):
        serializer = CreateBookingSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data

        try:
            staff = Staff.objects.get(
                id=data['staff_id'], business_id=data['business_id'], is_active=True
            )
        except Staff.DoesNotExist:
            return Response({'error': 'სპეციალისტი ვერ მოიძებნა'}, status=status.HTTP_404_NOT_FOUND)

        try:
            service = Service.objects.get(
                id=data['service_id'], business_id=data['business_id'], is_active=True
            )
        except Service.DoesNotExist:
            return Response({'error': 'სერვისი ვერ მოიძებნა'}, status=status.HTTP_404_NOT_FOUND)

        # ბოლო შემოწმება — ჯავშანი ჯერ კიდევ თავისუფალია?
        conflict = Booking.objects.filter(
            staff=staff,
            booking_date=data['booking_date'],
            start_time=data['start_time'],
            status=Booking.STATUS_CONFIRMED
        ).exists()

        if conflict:
            return Response(
                {'error': 'ეს დრო სხვამ მოასწრო. გთხოვთ სხვა დრო აირჩიოთ.'},
                status=status.HTTP_409_CONFLICT
            )

        booking = Booking.objects.create(
            business_id=data['business_id'],
            staff=staff,
            service=service,
            client_name=data['client_name'],
            client_phone=data['client_phone'],
            client_social_id=data.get('client_social_id', ''),
            booking_date=data['booking_date'],
            start_time=data['start_time'],
            notes=data.get('notes', ''),
        )

        # სტაფს მიდის მეილი
        try:
            send_booking_confirmation(booking)
        except Exception:
            pass  # მეილი ვერ გაიგზავნა, მაგრამ ჯავშანი მაინც ფიქსირდება

        return Response({
            'success': True,
            'booking_id': str(booking.id),
            'message': (
                f"✅ ჯავშანი დადასტურდა!\n"
                f"სერვისი: {service.name}\n"
                f"სპეციალისტი: {staff.name}\n"
                f"თარიღი: {booking.booking_date}\n"
                f"დრო: {booking.start_time.strftime('%H:%M')} – {booking.end_time.strftime('%H:%M')}"
            ),
            'details': BookingSerializer(booking).data,
        }, status=status.HTTP_201_CREATED)


class GetActiveBookingsView(APIView):
    """
    Tool 3: get_active_bookings
    GET /api/bookings/active/?client_social_id=&business_id=

    AI ამ endpoint-ს იყენებს როცა კლიენტი ამბობს:
    "ჩემი ჯავშნები ნახე" ან "გაუქმება მინდა"
    """
    def get(self, request):
        client_social_id = request.query_params.get('client_social_id')
        business_id = request.query_params.get('business_id')

        if not all([client_social_id, business_id]):
            return Response(
                {'error': 'client_social_id და business_id სავალდებულოა'},
                status=status.HTTP_400_BAD_REQUEST
            )

        bookings = Booking.objects.filter(
            client_social_id=client_social_id,
            business_id=business_id,
            booking_date__gte=date.today(),
            status=Booking.STATUS_CONFIRMED
        ).order_by('booking_date', 'start_time')

        return Response({
            'count': bookings.count(),
            'bookings': BookingSerializer(bookings, many=True).data,
        })


class CancelBookingView(APIView):
    """
    Tool 4: cancel_booking
    PATCH /api/bookings/<booking_id>/cancel/

    AI ამ endpoint-ს იყენებს კლიენტის საბოლოო დასტურის შემდეგ.
    უსაფრთხოება: client_social_id უნდა ემთხვეოდეს ჯავშნის მფლობელს.
    """
    def patch(self, request, booking_id):
        client_social_id = request.data.get('client_social_id')
        business_id = request.data.get('business_id')

        if not all([client_social_id, business_id]):
            return Response(
                {'error': 'client_social_id და business_id სავალდებულოა'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            booking = Booking.objects.get(
                id=booking_id,
                business_id=business_id,
                client_social_id=client_social_id,
                status=Booking.STATUS_CONFIRMED
            )
        except Booking.DoesNotExist:
            return Response(
                {'error': 'ჯავშანი ვერ მოიძებნა ან უკვე გაუქმებულია'},
                status=status.HTTP_404_NOT_FOUND
            )

        booking.status = Booking.STATUS_CANCELLED
        booking.save()

        # სტაფს მიდის გაუქმების მეილი
        try:
            send_booking_cancellation(booking)
        except Exception:
            pass

        return Response({
            'success': True,
            'message': (
                f"❌ ჯავშანი გაუქმდა.\n"
                f"სერვისი: {booking.service.name}\n"
                f"თარიღი: {booking.booking_date}, "
                f"{booking.start_time.strftime('%H:%M')}"
            ),
            'booking_id': str(booking.id),
        })
