from django.urls import path
from . import views

from rest_framework.routers import DefaultRouter
from .api_views import BookingViewSet

urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('venues/', views.stadium_list, name='stadium_list'),
    path('venues/<slug:slug>/', views.stadium_detail, name='stadium_detail'),
    path('booking/<int:pk>/success/', views.booking_success, name='booking_success'),
    path('info/', views.info, name='info'),

    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/stadiums/', views.dash_stadiums, name='dash_stadiums'),
    path('dashboard/stadiums/new/', views.dash_stadium_form, name='dash_stadium_create'),
    path('dashboard/stadiums/<slug:slug>/edit/', views.dash_stadium_form, name='dash_stadium_edit'),
    path('dashboard/stadiums/<slug:slug>/delete/', views.dash_stadium_delete, name='dash_stadium_delete'),

    path('dashboard/bookings/', views.dash_bookings, name='dash_bookings'),
    path('dashboard/bookings/new/', views.dash_booking_form, name='dash_booking_create'),
    path('dashboard/bookings/<int:pk>/edit/', views.dash_booking_form, name='dash_booking_edit'),
    path('dashboard/bookings/<int:pk>/status/<str:status>/', views.dash_booking_status, name='dash_booking_status'),
    path('dashboard/bookings/<int:pk>/delete/', views.dash_booking_delete, name='dash_booking_delete'),
]

router = DefaultRouter()
router.register(r'api/bookings', BookingViewSet)

urlpatterns += router.urls