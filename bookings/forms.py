from datetime import time

from django import forms
from django.utils import timezone
from .models import Booking, Stadium


# 24-hour time slots in 30-minute steps, e.g. ("06:00", "06:00") … ("23:30", "23:30")
TIME_SLOTS = [
    (f"{h:02d}:{m:02d}", f"{h:02d}:{m:02d}")
    for h in range(0, 24)
    for m in (0, 30)
]


class BookingForm(forms.ModelForm):
    """Public-facing booking request form."""

    # Override the time fields to use explicit 24-hour dropdowns so the
    # rendering never depends on the browser's locale (no AM/PM).
    start_time = forms.TimeField(
        widget=forms.Select(choices=TIME_SLOTS, attrs={'class': 'field'}),
        input_formats=['%H:%M', '%H:%M:%S'],
    )
    end_time = forms.TimeField(
        widget=forms.Select(choices=TIME_SLOTS, attrs={'class': 'field'}),
        input_formats=['%H:%M', '%H:%M:%S'],
    )

    class Meta:
        model = Booking
        fields = [
            'stadium', 'customer_name', 'customer_email', 'customer_phone',
            'date', 'start_time', 'end_time', 'notes',
        ]
        widgets = {
            'stadium': forms.Select(attrs={'class': 'field'}),
            'customer_name': forms.TextInput(attrs={'class': 'field', 'placeholder': 'Nama lengkap'}),
            'customer_email': forms.EmailInput(attrs={'class': 'field', 'placeholder': 'kamu@email.com'}),
            'customer_phone': forms.TextInput(attrs={'class': 'field', 'placeholder': '+62…'}),
            'date': forms.DateInput(attrs={'class': 'field', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'field', 'rows': 3, 'placeholder': 'Ada yang perlu kami tahu?'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['stadium'].queryset = Stadium.objects.filter(is_active=True)
        self.fields['customer_phone'].required = False
        self.fields['notes'].required = False

        # Normalise existing time values to "HH:MM" so the dropdown preselects
        # the right option when editing a booking.
        for fname in ('start_time', 'end_time'):
            val = self.initial.get(fname)
            if val is None and self.instance and self.instance.pk:
                val = getattr(self.instance, fname, None)
            if isinstance(val, time):
                self.initial[fname] = val.strftime('%H:%M')

    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.localdate():
            raise forms.ValidationError("Tidak bisa memesan tanggal yang sudah lewat.")
        return date

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_time')
        end = cleaned.get('end_time')
        stadium = cleaned.get('stadium')
        date = cleaned.get('date')

        if start and end:
            if end <= start:
                raise forms.ValidationError("Jam selesai harus setelah jam mulai.")
            if stadium:
                if start < stadium.opens_at or end > stadium.closes_at:
                    raise forms.ValidationError(
                        f"{stadium.name} buka {stadium.opens_at:%H:%M}–{stadium.closes_at:%H:%M}."
                    )

        # Cek bentrok dengan booking yang dikonfirmasi/menunggu di hari yang sama.
        if stadium and date and start and end:
            clashes = Booking.objects.filter(
                stadium=stadium, date=date,
            ).exclude(status='cancelled').filter(
                start_time__lt=end, end_time__gt=start,
            )
            if self.instance.pk:
                clashes = clashes.exclude(pk=self.instance.pk)
            if clashes.exists():
                raise forms.ValidationError(
                    "Jadwal tersebut bentrok dengan booking yang sudah ada. Pilih jam lain."
                )
        return cleaned
