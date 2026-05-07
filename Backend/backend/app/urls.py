from django.urls import path
from .views import (
    get_movies, get_shows, get_seats, get_seats_by_movie, signup, login, 
    save_contact_details, payment_api, payment_detail, book_seats, final_booking, 
    final_booking_detail, get_bookings, get_booking_detail
)

urlpatterns = [
    # Movies
    path('movies/', get_movies, name='get_movies'),
    
    # Shows
    path('shows/<int:movie_id>/', get_shows, name='get_shows'),
    
    # Seats
    path('seats/<int:show_id>/', get_seats, name='get_seats'),
    path('seats-by-movie/<int:movie_id>/', get_seats_by_movie, name='get_seats_by_movie'),
    
    # Seats Booking
    path('book-seats/', book_seats, name='book_seats'),
    
    # Authentication
    path('login/', login, name='login'),
    path('signup/', signup, name='signup'),
    
    # Contact
    path('contact/', save_contact_details, name='save_contact_details'),
    
    # Payment
    path('payment/', payment_api, name='payment_api'),
    path('payment/<int:id>/', payment_detail, name='payment_detail'),
    
    # Bookings
    path('bookings/', get_bookings, name='get_bookings'),
    path('bookings/<int:id>/', get_booking_detail, name='get_booking_detail'),
    
    # Final Booking
    path('final-booking/', final_booking, name='final_booking'),
    path('final-booking/<int:id>/', final_booking_detail, name='final_booking_detail'),
]
