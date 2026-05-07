from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Theatre(models.Model):
    name=models.CharField(max_length=100)
    location=models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Screen(models.Model):
    theatre = models.ForeignKey(Theatre,on_delete = models.CASCADE)
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.theatre.name} - {self.name}"

class Seat(models.Model):
    screen = models.ForeignKey(Screen, on_delete=models.CASCADE)
    seat_number = models.CharField(max_length=10)
    seat_type = models.CharField(max_length=20)
    price = models.IntegerField(default=0)
    is_booked = models.BooleanField(default=False)
    booked_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    booking_id = models.CharField(max_length=30, null=True, blank=True)

    def __str__(self):
        return f"{self.screen} - {self.seat_number}"

class Movie(models.Model):
    name = models.CharField(max_length=100)
    genre = models.CharField(max_length=100, blank=True, default='')
    duration = models.CharField(max_length=20, default='0h 0m')
    rating = models.FloatField(default=0.0)
    language = models.CharField(max_length=50, default='Tamil')

    def __str__(self):
        return self.name

class Show(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE)
    screen = models.ForeignKey(Screen, on_delete=models.CASCADE)
    time = models.DateTimeField()

    def __str__(self):
        return f"{self.movie.name} at {self.screen} on {self.time}"

class Booking(models.Model):
    user_name = models.CharField(max_length=100)
    show = models.ForeignKey(Show, on_delete=models.CASCADE)
    seats = models.ManyToManyField(Seat)
    total_price = models.IntegerField(default=0)

    def __str__(self):
        return f"Booking by {self.user_name} for {self.show}"

class ContactDetails(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=10)
    def __str__(self):
        return self.full_name

class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    booking_id = models.CharField(max_length=30)
    transaction_id = models.CharField(max_length=30, unique=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Payment {self.transaction_id} by {self.user}"
    payment_method = models.CharField(max_length=50)
    payment_status = models.CharField(max_length=20, default="Success")
    movie_name = models.CharField(max_length=100, blank=True, null=True)
    theatre_name = models.CharField(max_length=150, blank=True, null=True)
    show_date = models.DateField(blank=True, null=True)
    show_time = models.TimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.transaction_id


class FinalBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    booking_id = models.CharField(max_length=30, unique=True)
    transaction_id = models.CharField(max_length=30, unique=True)

    movie_name = models.CharField(max_length=100)
    theatre_name = models.CharField(max_length=150)

    show_date = models.DateField()
    show_time = models.TimeField()

    selected_seats = models.CharField(max_length=200)
    ticket_count = models.IntegerField()

    ticket_price = models.DecimalField(max_digits=10, decimal_places=2)
    convenience_fee = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    user_name = models.CharField(max_length=100)
    user_email = models.EmailField()
    user_phone = models.CharField(max_length=15)

    payment_method = models.CharField(max_length=50)
    payment_status = models.CharField(max_length=20, default="Success")

    booked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.booking_id



