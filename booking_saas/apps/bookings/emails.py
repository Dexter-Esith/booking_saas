import resend
from decouple import config

resend.api_key = config('RESEND_API_KEY')


def send_booking_confirmation(booking):
    """
    სტაფს ეგზავნება მეილი ახალი ჯავშნის შესახებ.
    """
    resend.Emails.send({
        "from": config('DEFAULT_FROM_EMAIL'),
        "to": booking.staff.email,
        "subject": f"ახალი ჯავშანი — {booking.booking_date} {booking.start_time.strftime('%H:%M')}",
        "html": f"""
            <h2>ახალი ჯავშანი</h2>
            <p><b>კლიენტი:</b> {booking.client_name}</p>
            <p><b>ტელეფონი:</b> {booking.client_phone}</p>
            <p><b>სერვისი:</b> {booking.service.name}</p>
            <p><b>თარიღი:</b> {booking.booking_date}</p>
            <p><b>დრო:</b> {booking.start_time.strftime('%H:%M')} – {booking.end_time.strftime('%H:%M')}</p>
        """,
    })


def send_booking_cancellation(booking):
    """
    სტაფს ეგზავნება მეილი ჯავშნის გაუქმების შესახებ.
    """
    resend.Emails.send({
        "from": config('DEFAULT_FROM_EMAIL'),
        "to": booking.staff.email,
        "subject": f"ჯავშანი გაუქმდა — {booking.booking_date} {booking.start_time.strftime('%H:%M')}",
        "html": f"""
            <h2>ჯავშანი გაუქმდა</h2>
            <p><b>კლიენტი:</b> {booking.client_name}</p>
            <p><b>სერვისი:</b> {booking.service.name}</p>
            <p><b>თარიღი:</b> {booking.booking_date}</p>
            <p><b>დრო:</b> {booking.start_time.strftime('%H:%M')}</p>
        """,
    })