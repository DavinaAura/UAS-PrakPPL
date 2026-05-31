from datetime import time, datetime, date as date_cls

from django.db import models
from django.urls import reverse
from django.utils import timezone


class Stadium(models.Model):
    """A bookable sports venue."""

    SURFACE_CHOICES = [
        ('grass', 'Rumput Alami'),
        ('turf', 'Rumput Sintetis'),
        ('hardcourt', 'Lantai Keras'),
        ('indoor', 'Aula Indoor'),
    ]

    name = models.CharField('Nama', max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    city = models.CharField('Kota', max_length=80)
    address = models.CharField('Alamat', max_length=240, blank=True)
    sport = models.CharField('Olahraga', max_length=60, help_text="mis. Sepak Bola, Futsal, Basket")
    surface = models.CharField('Permukaan', max_length=20, choices=SURFACE_CHOICES, default='grass')
    capacity = models.PositiveIntegerField('Kapasitas', default=0, help_text="Kapasitas penonton")
    price_per_hour = models.DecimalField('Tarif per jam', max_digits=10, decimal_places=0, help_text="Harga dalam IDR per jam")
    description = models.TextField('Deskripsi', blank=True)
    image = models.ImageField('Gambar', upload_to='stadiums/', blank=True, null=True)
    is_active = models.BooleanField('Aktif', default=True)
    opens_at = models.TimeField('Jam buka', default=time(6, 0))
    closes_at = models.TimeField('Jam tutup', default=time(23, 0))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Venue'
        verbose_name_plural = 'Venue'

    def __str__(self):
        return f"{self.name} — {self.city}"

    def get_absolute_url(self):
        return reverse('stadium_detail', kwargs={'slug': self.slug})


class Booking(models.Model):
    """A reservation of a stadium for a time slot."""

    STATUS_CHOICES = [
        ('pending', 'Menunggu'),
        ('confirmed', 'Dikonfirmasi'),
        ('cancelled', 'Dibatalkan'),
    ]

    stadium = models.ForeignKey(Stadium, on_delete=models.CASCADE, related_name='bookings', verbose_name='Venue')
    customer_name = models.CharField('Nama pelanggan', max_length=120)
    customer_email = models.EmailField('Email')
    customer_phone = models.CharField('Telepon', max_length=30, blank=True)
    date = models.DateField('Tanggal')
    start_time = models.TimeField('Jam mulai')
    end_time = models.TimeField('Jam selesai')
    status = models.CharField('Status', max_length=12, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField('Catatan', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', 'start_time']
        verbose_name = 'Booking'
        verbose_name_plural = 'Booking'

    def __str__(self):
        return f"{self.stadium.name} · {self.date} {self.start_time:%H:%M}"

    @property
    def is_past(self):
        return self.date < timezone.localdate()

    @property
    def duration_hours(self):
        """Durasi booking dalam jam (desimal), mis. 1.5 untuk 07:30–09:00."""
        if not self.start_time or not self.end_time:
            return 0
        ref = date_cls.min
        delta = datetime.combine(ref, self.end_time) - datetime.combine(ref, self.start_time)
        return delta.total_seconds() / 3600

    @property
    def total_price(self):
        """Total harga = durasi (jam) × tarif per jam venue."""
        return int(round(self.duration_hours * float(self.stadium.price_per_hour)))
