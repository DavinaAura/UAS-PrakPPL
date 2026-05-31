from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone

from .models import Stadium, Booking
from .forms import BookingForm


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------

def home(request):
    """Landing page with featured venues."""
    stadiums = Stadium.objects.filter(is_active=True)
    featured = stadiums[:3]
    stats = {
        'venues': stadiums.count(),
        'cities': stadiums.values('city').distinct().count(),
        'bookings': Booking.objects.exclude(status='cancelled').count(),
    }
    return render(request, 'bookings/home.html', {
        'featured': featured,
        'stats': stats,
    })


def stadium_list(request):
    """Browse / search all active venues."""
    query = request.GET.get('q', '').strip()
    sport = request.GET.get('sport', '').strip()
    stadiums = Stadium.objects.filter(is_active=True)

    if query:
        stadiums = stadiums.filter(
            Q(name__icontains=query) | Q(city__icontains=query) | Q(sport__icontains=query)
        )
    if sport:
        stadiums = stadiums.filter(sport__iexact=sport)

    sports = (
        Stadium.objects.filter(is_active=True)
        .values_list('sport', flat=True).distinct()
    )
    return render(request, 'bookings/stadium_list.html', {
        'stadiums': stadiums,
        'query': query,
        'sports': sorted(set(sports)),
        'active_sport': sport,
    })


def stadium_detail(request, slug):
    """Venue detail + booking form."""
    stadium = get_object_or_404(Stadium, slug=slug, is_active=True)

    if request.method == 'POST':
        form = BookingForm(request.POST, initial={'stadium': stadium})
        if form.is_valid():
            booking = form.save()
            messages.success(
                request,
                f"Permintaan booking untuk {booking.stadium.name} pada "
                f"{booking.date:%d %b %Y} telah diterima. Akan segera kami konfirmasi!"
            )
            return redirect('booking_success', pk=booking.pk)
    else:
        form = BookingForm(initial={'stadium': stadium})

    upcoming = stadium.bookings.exclude(status='cancelled').filter(
        date__gte=timezone.localdate()
    )[:8]
    return render(request, 'bookings/stadium_detail.html', {
        'stadium': stadium,
        'form': form,
        'upcoming': upcoming,
    })


def booking_success(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    return render(request, 'bookings/booking_success.html', {'booking': booking})


def info(request):
    """Static info / how-it-works page."""
    return render(request, 'bookings/info.html')


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, "Selamat datang kembali, Anda berhasil masuk.")
            return redirect(request.GET.get('next') or 'dashboard')
        messages.error(request, "Username atau password salah.")
    else:
        form = AuthenticationForm()
    return render(request, 'bookings/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "Anda telah keluar.")
    return redirect('home')


# ---------------------------------------------------------------------------
# Admin dashboard (login required) — full CRUD
# ---------------------------------------------------------------------------

@login_required
def dashboard(request):
    today = timezone.localdate()
    bookings = Booking.objects.select_related('stadium')
    context = {
        'total_stadiums': Stadium.objects.count(),
        'total_bookings': bookings.count(),
        'pending': bookings.filter(status='pending').count(),
        'today_bookings': bookings.filter(date=today).exclude(status='cancelled'),
        'recent': bookings[:8],
        'by_status': bookings.values('status').annotate(n=Count('id')),
    }
    return render(request, 'bookings/dashboard/index.html', context)


# --- Stadium CRUD ----------------------------------------------------------

@login_required
def dash_stadiums(request):
    stadiums = Stadium.objects.annotate(booking_count=Count('bookings'))
    return render(request, 'bookings/dashboard/stadiums.html', {'stadiums': stadiums})


@login_required
def dash_stadium_form(request, slug=None):
    from django.forms import ModelForm
    from django.utils.text import slugify

    stadium = get_object_or_404(Stadium, slug=slug) if slug else None

    class StadiumForm(ModelForm):
        class Meta:
            model = Stadium
            fields = [
                'name', 'city', 'address', 'sport', 'surface', 'capacity',
                'price_per_hour', 'description', 'image', 'opens_at',
                'closes_at', 'is_active',
            ]

    if request.method == 'POST':
        form = StadiumForm(request.POST, request.FILES, instance=stadium)
        if form.is_valid():
            obj = form.save(commit=False)
            if not obj.slug:
                base = slugify(obj.name)
                candidate, i = base, 1
                while Stadium.objects.filter(slug=candidate).exclude(pk=obj.pk).exists():
                    i += 1
                    candidate = f"{base}-{i}"
                obj.slug = candidate
            obj.save()
            messages.success(request, f"Venue '{obj.name}' tersimpan.")
            return redirect('dash_stadiums')
    else:
        form = StadiumForm(instance=stadium)

    return render(request, 'bookings/dashboard/stadium_form.html', {
        'form': form,
        'stadium': stadium,
    })


@login_required
def dash_stadium_delete(request, slug):
    stadium = get_object_or_404(Stadium, slug=slug)
    if request.method == 'POST':
        name = stadium.name
        stadium.delete()
        messages.success(request, f"Venue '{name}' dihapus.")
        return redirect('dash_stadiums')
    return render(request, 'bookings/dashboard/confirm_delete.html', {
        'object': stadium,
        'kind': 'stadium',
        'cancel_url': 'dash_stadiums',
    })


# --- Booking CRUD ----------------------------------------------------------

@login_required
def dash_bookings(request):
    status = request.GET.get('status', '').strip()
    bookings = Booking.objects.select_related('stadium')
    if status:
        bookings = bookings.filter(status=status)
    return render(request, 'bookings/dashboard/bookings.html', {
        'bookings': bookings,
        'active_status': status,
        'status_choices': Booking.STATUS_CHOICES,
    })


@login_required
def dash_booking_form(request, pk=None):
    booking = get_object_or_404(Booking, pk=pk) if pk else None
    if request.method == 'POST':
        form = BookingForm(request.POST, instance=booking)
        # Admin may edit status too.
        if form.is_valid():
            obj = form.save(commit=False)
            new_status = request.POST.get('status')
            if new_status in dict(Booking.STATUS_CHOICES):
                obj.status = new_status
            obj.save()
            messages.success(request, "Booking tersimpan.")
            return redirect('dash_bookings')
    else:
        form = BookingForm(instance=booking)
    return render(request, 'bookings/dashboard/booking_form.html', {
        'form': form,
        'booking': booking,
        'status_choices': Booking.STATUS_CHOICES,
    })


@login_required
def dash_booking_status(request, pk, status):
    """Quick status change from the list."""
    booking = get_object_or_404(Booking, pk=pk)
    if status in dict(Booking.STATUS_CHOICES):
        booking.status = status
        booking.save(update_fields=['status'])
        status_label = dict(Booking.STATUS_CHOICES)[status]
        messages.success(request, f"Booking ditandai {status_label}.")
    return redirect('dash_bookings')


@login_required
def dash_booking_delete(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == 'POST':
        booking.delete()
        messages.success(request, "Booking dihapus.")
        return redirect('dash_bookings')
    return render(request, 'bookings/dashboard/confirm_delete.html', {
        'object': booking,
        'kind': 'booking',
        'cancel_url': 'dash_bookings',
    })
