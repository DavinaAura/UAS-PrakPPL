# KICKOFF — Stadium Booking

A stadium/pitch booking web app built with **Django**. The public can browse venues
and request bookings without an account; venue admins log into a private dashboard to
manage venues and bookings (full CRUD). Styled with a custom "floodlit pitch" design —
charcoal turf, electric-lime floodlights, and scoreboard typography.

---

## Features

### Public (no login required)
- **Landing page** with live stats and featured venues
- **Venues listing** with search (name / city / sport) and sport filters
- **Venue detail** page with an instant, clash-checked booking form
- **Booking confirmation** slip with a reference number
- **How it works / info** page with FAQ

### Admin dashboard (login required)
- Secure login — every dashboard page is protected and redirects anonymous users to `/login/`
- **Overview** with KPIs (total bookings, pending, venues, today's fixtures)
- **Venues CRUD** — create, read, update, delete venues (with image upload)
- **Bookings CRUD** — create, edit, delete, and quick-confirm/cancel bookings
- Built-in **Django Admin** at `/admin/` as a bonus management surface

### Smart rules
- Bookings can't be made in the past
- Times must fall within the venue's opening hours
- Overlapping time slots on the same venue/day are automatically rejected

---

## Tech stack

| Layer    | Choice                          |
|----------|---------------------------------|
| Backend  | Django 5.2 (Python 3.12)        |
| Database | SQLite (default, zero-config)   |
| Frontend | Django templates + custom CSS   |
| Images   | Pillow (ImageField)             |
| Fonts    | Anton, Hanken Grotesk, Space Mono (Google Fonts) |

---

## Getting started

### 1. Prerequisites
- Python 3.10+ (developed on 3.12)
- `pip`

### 2. Install dependencies

It's recommended to use a virtual environment.

```bash
# from the project root (the folder containing manage.py)
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Set up the database

```bash
python manage.py migrate
```

### 4. Seed demo data (recommended)

This creates an **admin user**, six sample venues, and a few bookings:

```bash
python manage.py seed
```

> Default admin credentials: **`admin`** / **`admin12345`**
> Use `python manage.py seed --reset` to wipe venues/bookings and re-seed.

If you'd rather create your own admin instead of seeding:

```bash
python manage.py createsuperuser
```

### 5. Run the development server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

---

## Usage

### As a visitor
1. Visit the home page and click **Find a venue**.
2. Search or filter, then open a venue.
3. Fill in the booking form (name, email, date, time) and submit.
4. You'll get a confirmation slip with a reference number. New requests start as **Pending**.

### As an admin
1. Go to **http://127.0.0.1:8000/login/** directly (the admin login is intentionally
   not linked from any public page, so it isn't advertised to regular visitors).
2. Sign in with your admin credentials.
3. From the **dashboard** you can:
   - Add / edit / delete **venues** under **Venues**
   - Review, edit, confirm, cancel, or delete **bookings** under **Bookings**
4. The classic **Django Admin** is also available at **http://127.0.0.1:8000/admin/**.

---

## Project structure

```
stadium_booking/        Project settings & root URLs
bookings/               Main app
├── models.py           Stadium & Booking models
├── views.py            Public pages, auth, dashboard CRUD
├── forms.py            Booking form with validation (overlap, hours, past dates)
├── urls.py             App routes
├── admin.py            Django Admin registrations
└── management/commands/seed.py   Demo data seeder
templates/              HTML templates
├── base.html           Public site layout
└── bookings/
    ├── home.html, stadium_list.html, stadium_detail.html, ...
    └── dashboard/      Dashboard layout + CRUD pages
static/css/             app.css (public) + dashboard.css
media/                  Uploaded venue images (created at runtime)
```

---

## Routes reference

| URL                                   | Access  | Purpose                     |
|---------------------------------------|---------|-----------------------------|
| `/`                                   | Public  | Landing page                |
| `/venues/`                            | Public  | Browse / search venues      |
| `/venues/<slug>/`                     | Public  | Venue detail + booking form |
| `/info/`                              | Public  | How it works / FAQ          |
| `/login/`, `/logout/`                 | Public  | Auth                        |
| `/dashboard/`                         | Admin   | Overview                    |
| `/dashboard/stadiums/`                | Admin   | Venue list + CRUD           |
| `/dashboard/bookings/`                | Admin   | Booking list + CRUD         |
| `/admin/`                             | Admin   | Django Admin                |

---

## Notes & production checklist

This project ships with development-friendly defaults. Before deploying:

- Set `DEBUG = False` and a strong, secret `SECRET_KEY` (use an environment variable)
- Configure `ALLOWED_HOSTS` for your domain
- Use a production database (e.g. PostgreSQL) instead of SQLite
- Serve static files via `python manage.py collectstatic` + a web server / CDN
- Put the app behind HTTPS

---

## License

MIT
