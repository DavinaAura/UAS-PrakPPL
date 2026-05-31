from datetime import time, timedelta

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.text import slugify

from bookings.models import Stadium, Booking


VENUES = [
    {
        'name': 'Stadion Harapan Bangsa', 'city': 'Banda Aceh', 'sport': 'Sepak Bola',
        'surface': 'grass', 'capacity': 45000, 'price_per_hour': 850000,
        'address': 'Jl. Stadion, Lhong Raya, Banda Aceh',
        'description': 'Stadion kebanggaan Aceh dengan rumput alami standar nasional dan menara lampu sorot. Markas Persiraja Banda Aceh.',
    },
    {
        'name': 'Lampineung Futsal Center', 'city': 'Banda Aceh', 'sport': 'Futsal',
        'surface': 'turf', 'capacity': 200, 'price_per_hour': 160000,
        'address': 'Jl. T. Nyak Arief, Lampineung, Banda Aceh',
        'description': 'Lapangan futsal indoor dengan rumput sintetis empuk dan garis lapangan tegas. Cocok untuk liga 5 lawan 5.',
    },
    {
        'name': 'GOR KONI Lhokseumawe', 'city': 'Lhokseumawe', 'sport': 'Basket',
        'surface': 'hardcourt', 'capacity': 1500, 'price_per_hour': 280000,
        'address': 'Jl. Merdeka, Banda Sakti, Lhokseumawe',
        'description': 'Lantai keras standar dengan ring berkualitas dan tribun penonton. Siap untuk pertandingan dan latihan rutin.',
    },
    {
        'name': 'Sabang Seaside Pitch', 'city': 'Sabang', 'sport': 'Sepak Bola',
        'surface': 'turf', 'capacity': 600, 'price_per_hour': 380000,
        'address': 'Jl. Diponegoro, Kota Atas, Sabang',
        'description': 'Lapangan turf 7 lawan 7 tepi pantai dengan angin laut dan lampu sorot LED. Pemandangan terbaik di Pulau Weh.',
    },
    {
        'name': 'Smash Arena Langsa', 'city': 'Langsa', 'sport': 'Bulutangkis',
        'surface': 'indoor', 'capacity': 150, 'price_per_hour': 80000,
        'address': 'Jl. Ahmad Yani, Langsa Kota, Langsa',
        'description': 'Empat lapangan ramah kok dengan pencahayaan anti-silau dan lantai kayu. Nyaman untuk komunitas dan turnamen lokal.',
    },
    {
        'name': 'Meulaboh Sport Center', 'city': 'Meulaboh', 'sport': 'Sepak Bola',
        'surface': 'grass', 'capacity': 3000, 'price_per_hour': 500000,
        'address': 'Jl. Nasional, Johan Pahlawan, Meulaboh',
        'description': 'Lapangan rumput alami ukuran penuh dengan drainase baik dan lampu sorot. Pusat olahraga Aceh Barat.',
    },
]


class Command(BaseCommand):
    help = 'Seed the database with demo venues, an admin user, and sample bookings.'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Delete existing venues/bookings first.')

    def handle(self, *args, **options):
        if options['reset']:
            Booking.objects.all().delete()
            Stadium.objects.all().delete()
            self.stdout.write(self.style.WARNING('Menghapus venue dan booking yang ada.'))

        # Admin user
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@kickoff.test', 'admin12345')
            self.stdout.write(self.style.SUCCESS('Membuat superuser: admin / admin12345'))
        else:
            self.stdout.write('Superuser "admin" sudah ada, dilewati.')

        # Venues
        created = 0
        for v in VENUES:
            slug = slugify(v['name'])
            stadium, was_created = Stadium.objects.get_or_create(
                slug=slug,
                defaults={
                    **v,
                    'opens_at': time(6, 0),
                    'closes_at': time(23, 0),
                    'is_active': True,
                },
            )
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f'Venue siap ({created} baru).'))

        # Sample bookings
        if not Booking.objects.exists():
            today = timezone.localdate()
            stadiums = list(Stadium.objects.all())
            samples = [
                (stadiums[0], 0, time(19, 0), time(21, 0), 'Andi Pratama', 'andi@example.com', 'confirmed'),
                (stadiums[1], 1, time(20, 0), time(21, 0), 'Budi Santoso', 'budi@example.com', 'pending'),
                (stadiums[2], 2, time(18, 0), time(20, 0), 'Citra Dewi', 'citra@example.com', 'confirmed'),
                (stadiums[0], 0, time(7, 0), time(9, 0), 'Eka Putri', 'eka@example.com', 'pending'),
            ]
            for st, day_offset, start, end, name, email, status in samples:
                Booking.objects.create(
                    stadium=st,
                    customer_name=name,
                    customer_email=email,
                    customer_phone='+62 812 0000 0000',
                    date=today + timedelta(days=day_offset),
                    start_time=start,
                    end_time=end,
                    status=status,
                )
            self.stdout.write(self.style.SUCCESS('Membuat contoh booking.'))

        self.stdout.write(self.style.SUCCESS('\nSeeding selesai! Login di /login/ dengan admin / admin12345'))
