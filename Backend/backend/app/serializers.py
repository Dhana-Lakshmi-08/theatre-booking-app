from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Movie, Show, Seat, Booking, ContactDetails, Payment, FinalBooking, Theatre, Screen


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class TheatreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Theatre
        fields = ['id', 'name', 'location']


class ScreenSerializer(serializers.ModelSerializer):
    theatre = TheatreSerializer(read_only=True)
    theatre_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = Screen
        fields = ['id', 'name', 'theatre', 'theatre_id']


class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['id', 'name', 'genre', 'duration', 'rating', 'language']


class SeatSerializer(serializers.ModelSerializer):
    screen_name = serializers.CharField(source='screen.name', read_only=True)
    booked_by_username = serializers.CharField(source='booked_by.username', read_only=True)

    class Meta:
        model = Seat
        fields = ['id', 'seat_number', 'screen', 'screen_name', 'seat_type', 'price', 'is_booked', 'booked_by', 'booked_by_username', 'booking_id']


class ShowSerializer(serializers.ModelSerializer):
    movie = MovieSerializer(read_only=True)
    screen = ScreenSerializer(read_only=True)
    movie_id = serializers.IntegerField(write_only=True, required=False)
    screen_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = Show
        fields = ['id', 'movie', 'movie_id', 'screen', 'screen_id', 'time']


class BookingSerializer(serializers.ModelSerializer):
    show = ShowSerializer(read_only=True)
    show_id = serializers.IntegerField(write_only=True, required=False)
    seats = SeatSerializer(many=True, read_only=True)
    seat_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)

    class Meta:
        model = Booking
        fields = ['id', 'user_name', 'show', 'show_id', 'seats', 'seat_ids', 'total_price']


class ContactDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactDetails
        fields = ['id', 'user', 'full_name', 'email', 'phone']
        extra_kwargs = {
            'user': {'required': False, 'allow_null': True}
        }

    def validate_phone(self, value):
        if not value.isdigit() or len(value) != 10:
            raise serializers.ValidationError("Phone number must be exactly 10 digits.")
        return value


class PaymentSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Payment
        fields = ['id', 'user', 'user_username', 'booking_id', 'transaction_id', 'amount', 'payment_method', 'payment_status', 'movie_name', 'theatre_name', 'show_date', 'show_time', 'created_at']


class FinalBookingSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = FinalBooking
        fields = ['id', 'user', 'user_username', 'booking_id', 'transaction_id', 'movie_name', 'theatre_name', 'show_date', 'show_time', 'selected_seats', 'ticket_count', 'ticket_price', 'convenience_fee', 'total_price', 'user_name', 'user_email', 'user_phone', 'payment_method', 'payment_status', 'booked_at']
