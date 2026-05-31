from django.contrib import admin
from .models import Stadium, Booking


@admin.register(Stadium)
class StadiumAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'sport', 'surface', 'price_per_hour', 'is_active')
    list_filter = ('sport', 'surface', 'is_active', 'city')
    search_fields = ('name', 'city', 'sport')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('is_active',)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('stadium', 'customer_name', 'date', 'start_time', 'end_time', 'status')
    list_filter = ('status', 'date', 'stadium')
    search_fields = ('customer_name', 'customer_email', 'stadium__name')
    date_hierarchy = 'date'
    list_editable = ('status',)
    autocomplete_fields = ('stadium',)
