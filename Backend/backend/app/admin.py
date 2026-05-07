from django.contrib import admin
from .models import Theatre, Screen, Seat, Movie, Show, Booking, ContactDetails, Payment, FinalBooking


# Theatre Admin
@admin.register(Theatre)
class TheatreAdmin(admin.ModelAdmin):
    list_display = ['name', 'location']
    search_fields = ['name', 'location']
    ordering = ['name']


# Screen Admin
@admin.register(Screen)
class ScreenAdmin(admin.ModelAdmin):
    list_display = ['name', 'theatre']
    list_filter = ['theatre']
    search_fields = ['name', 'theatre__name']
    ordering = ['theatre', 'name']


# Seat Admin
@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ['seat_number', 'screen', 'seat_type', 'price', 'is_booked', 'booked_by']
    list_filter = ['screen', 'seat_type', 'is_booked']
    search_fields = ['seat_number', 'screen__name']
    readonly_fields = ['booked_by', 'booking_id']
    ordering = ['screen', 'seat_number']

    fieldsets = (
        ('Seat Information', {
            'fields': ('screen', 'seat_number', 'seat_type', 'price')
        }),
        ('Booking Status', {
            'fields': ('is_booked', 'booked_by', 'booking_id')
        }),
    )


# Movie Admin
@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ['name', 'genre', 'duration', 'rating', 'language']
    list_filter = ['language', 'genre', 'rating']
    search_fields = ['name', 'genre']
    ordering = ['name']

    fieldsets = (
        ('Movie Details', {
            'fields': ('name', 'genre', 'duration', 'language')
        }),
        ('Rating', {
            'fields': ('rating',)
        }),
    )


# Show Admin
@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ['movie', 'screen', 'time', 'get_theatre']
    list_filter = ['movie', 'screen__theatre', 'time']
    search_fields = ['movie__name', 'screen__name']
    ordering = ['-time']

    fieldsets = (
        ('Show Information', {
            'fields': ('movie', 'screen', 'time')
        }),
    )

    def get_theatre(self, obj):
        return obj.screen.theatre.name if obj.screen and obj.screen.theatre else 'N/A'
    get_theatre.short_description = 'Theatre'


# Booking Admin
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['user_name', 'show', 'total_price', 'get_seat_count']
    list_filter = ['show', 'show__movie']
    search_fields = ['user_name', 'show__movie__name']
    readonly_fields = ['seats']
    ordering = ['-id']

    fieldsets = (
        ('Booking Information', {
            'fields': ('user_name', 'show', 'total_price')
        }),
        ('Seats', {
            'fields': ('seats',)
        }),
    )

    def get_seat_count(self, obj):
        return obj.seats.count()
    get_seat_count.short_description = 'Seats'


# Contact Details Admin
@admin.register(ContactDetails)
class ContactDetailsAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'phone', 'user']
    list_filter = ['user']
    search_fields = ['full_name', 'email', 'phone']
    readonly_fields = ['user']
    ordering = ['-id']

    fieldsets = (
        ('Contact Information', {
            'fields': ('full_name', 'email', 'phone')
        }),
        ('User', {
            'fields': ('user',)
        }),
    )


# Payment Admin
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'booking_id', 'amount', 'payment_method', 'payment_status', 'movie_name', 'created_at']
    list_filter = ['payment_status', 'payment_method', 'created_at']
    search_fields = ['transaction_id', 'booking_id', 'movie_name', 'user__username']
    readonly_fields = ['transaction_id', 'created_at', 'user']
    ordering = ['-created_at']

    fieldsets = (
        ('Payment Information', {
            'fields': ('transaction_id', 'booking_id', 'amount', 'payment_method', 'payment_status', 'user')
        }),
        ('Movie Details', {
            'fields': ('movie_name', 'theatre_name', 'show_date', 'show_time')
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )


# Final Booking Admin
@admin.register(FinalBooking)
class FinalBookingAdmin(admin.ModelAdmin):
    list_display = ['booking_id', 'movie_name', 'theatre_name', 'show_date', 'show_time', 'ticket_count', 'total_price', 'booked_at']
    list_filter = ['show_date', 'payment_status', 'booked_at']
    search_fields = ['booking_id', 'transaction_id', 'movie_name', 'user__username']
    readonly_fields = ['booking_id', 'transaction_id', 'booked_at', 'user']
    ordering = ['-booked_at']

    fieldsets = (
        ('Booking Information', {
            'fields': ('booking_id', 'transaction_id', 'user')
        }),
        ('Movie Details', {
            'fields': ('movie_name', 'theatre_name', 'show_date', 'show_time')
        }),
        ('Seats', {
            'fields': ('selected_seats', 'ticket_count')
        }),
        ('Pricing', {
            'fields': ('ticket_price', 'convenience_fee', 'total_price')
        }),
        ('User Contact', {
            'fields': ('user_name', 'user_email', 'user_phone')
        }),
        ('Payment', {
            'fields': ('payment_method', 'payment_status')
        }),
        ('Timestamp', {
            'fields': ('booked_at',)
        }),
    )

