# Booking SaaS — გაშვების ინსტრუქცია

## პროექტის სტრუქტურა

```
booking_saas/
├── config/              ← settings, urls
├── apps/
│   ├── businesses/      ← Business, BusinessCategory, Subscription
│   ├── staff/           ← Staff, Schedule
│   ├── services/        ← Service (duration!), StaffService
│   ├── bookings/        ← Booking (end_time ავტომატური)
│   └── usage/           ← UsageLog (OpenAI + Meta ხარჯები)
├── manage.py
├── requirements.txt
└── .env
```

---

## ნაბიჯი 1: PostgreSQL-ის დაყენება (Windows)

1. გადი: https://www.postgresql.org/download/windows/
2. ჩამოტვირთე და დააყენე (ყველაფერი default)
3. პაროლი — დაიმახსოვრე, .env-ში გჭირდება
4. pgAdmin ავტომატურად დაყენდება

### ბაზის შექმნა pgAdmin-ში:
```
Servers → PostgreSQL → Databases → მარჯვენა კლიკი
→ Create → Database → Name: booking_saas → Save
```

---

## ნაბიჯი 2: პროექტის გამართვა

```bash
# გადადი პროექტის ფოლდერში
cd booking_saas

# Virtual environment
python -m venv venv

# გააქტიურება (Windows)
venv\Scripts\activate

# პაკეტების დაყენება
pip install -r requirements.txt

# .env.example → .env (გადაარქვი სახელი და შეავსე)
```

### .env შევსება:
```
SECRET_KEY=ნებისმიერი-გრძელი-სტრიქონი-აქ
DEBUG=True
DB_NAME=booking_saas
DB_USER=postgres
DB_PASSWORD=შენი-postgresql-პაროლი
DB_HOST=localhost
DB_PORT=5432
```

---

## ნაბიჯი 3: მიგრაცია და გაშვება

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Admin: http://127.0.0.1:8000/admin

---

## მოდელების ლოგიკა

| მოდელი | რისთვის |
|--------|---------|
| Business | ბიზნესი (სალონი, კლინიკა...) — multi-tenant საფუძველი |
| BusinessCategory | სალონი / სოლარიუმი / კლინიკა... |
| Subscription | პაკეტი + მესიჯების ლიმიტი |
| Staff | სპეციალისტი |
| Schedule | სამუშაო საათები კვირის მიხედვით |
| Service | სერვისი — ადმინი წერს duration-ს |
| StaffService | ვინ რომელ სერვისს სთავაზობს |
| Booking | ჯავშანი — end_time ავტომატური |
| UsageLog | OpenAI ტოკენები + Meta conversation ხარჯები |

---

## შემდეგი ეტაპი: API Endpoints (DRF)

- `GET /api/bookings/availability/` → check_availability
- `POST /api/bookings/create/` → create_booking
- `GET /api/bookings/active/` → get_active_bookings
- `PATCH /api/bookings/cancel/` → cancel_booking
