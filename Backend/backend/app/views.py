from django.shortcuts import render

# Create your views here.

from django.contrib.auth.models import User 
from django.contrib.auth import authenticate
from django.utils import timezone
from django.db import IntegrityError
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Movie, Show, Seat, Booking, ContactDetails, Payment, FinalBooking
from .serializers import MovieSerializer, ShowSerializer, SeatSerializer, UserSerializer, ContactDetailsSerializer, PaymentSerializer, FinalBookingSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    """
    User signup endpoint.
    Accepts POST request with: username, email, password
    Returns: {"message": "User created successfully"}
    """
    # Validate required fields
    if not request.data.get('username'):
        return Response(
            {"error": "Username is required"},
            status=status.HTTP_400_BAD_REQUEST
        )
    if not request.data.get('email'):
        return Response(
            {"error": "Email is required"},
            status=status.HTTP_400_BAD_REQUEST
        )
    if not request.data.get('password'):
        return Response(
            {"error": "Password is required"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if username already exists
    if User.objects.filter(username=request.data.get('username')).exists():
        return Response(
            {"error": "Username already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Check if email already exists
    if User.objects.filter(email=request.data.get('email')).exists():
        return Response(
            {"error": "Email already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        try:
            serializer.save()
            return Response(
                {"message": "User created successfully"},
                status=status.HTTP_201_CREATED
            )
        except IntegrityError as e:
            return Response(
                {"error": "Failed to create user"},
                status=status.HTTP_400_BAD_REQUEST
            )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(username=username, password=password)

    if user is not None:
        user.last_login = timezone.now()
        user.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            "message": "Login successful",
            "username": user.username,
            "email": user.email,
            "user_id": user.id,
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        })
    else:
        return Response({
            "error": "Invalid username or password"
        })

@api_view(['GET'])
@permission_classes([AllowAny])
def get_shows(request, movie_id):
    shows = Show.objects.filter(movie_id=movie_id)
    serializer = ShowSerializer(shows, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_movies(request):
    movies = Movie.objects.all()
    serializer = MovieSerializer(movies, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_seats(request, show_id):
    try:
        # Get the show
        show = Show.objects.get(id=show_id)
        
        # Check if seats exist for this screen
        seats = Seat.objects.filter(screen=show.screen)
        
        if seats.count() == 0:
            # Auto-create seats for the screen
            print(f"No seats found for screen {show.screen.id}, auto-creating seats...")
            
            # Define seat layout: Rows A-J, 12 seats per row (with aisle after 6)
            rows = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
            seats_per_row = 12
            
            for row in rows:
                for col in range(1, seats_per_row + 1):
                    seat_number = f"{row}{col}"
                    
                    # Determine seat type and price
                    if row in ['A', 'B']:
                        seat_type = 'Silver'
                        price = 150
                    elif row in ['C', 'D', 'E', 'F', 'G']:
                        seat_type = 'Gold'
                        price = 200
                    else:  # H, I, J
                        seat_type = 'Platinum'
                        price = 300
                    
                    # Create the seat
                    Seat.objects.create(
                        screen=show.screen,
                        seat_number=seat_number,
                        seat_type=seat_type,
                        price=price,
                        is_booked=False
                    )
            
            # Fetch the newly created seats
            seats = Seat.objects.filter(screen=show.screen)
            print(f"Created {seats.count()} seats for screen {show.screen.id}")
        
        serializer = SeatSerializer(seats, many=True)
        return Response(serializer.data)
        
    except Show.DoesNotExist:
        return Response({"error": f"Show {show_id} not found"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        print(f"Error in get_seats: {e}")
        return Response({"error": "Internal server error"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def get_seats_by_movie(request, movie_id):
    """
    Get seats for a movie by fetching all shows of the movie 
    and returning seats from the first show's screen
    """
    try:
        # Get the first show for the movie
        show = Show.objects.filter(movie_id=movie_id).first()
        if not show:
            return Response({"error": "No shows found for this movie"}, status=404)
        
        # Get seats for that show's screen
        seats = Seat.objects.filter(screen=show.screen)
        serializer = SeatSerializer(seats, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response({"error": str(e)}, status=404)

@api_view(['POST'])
@permission_classes([AllowAny])
def save_contact_details(request):
    data = request.data

    if not data.get('full_name'):
        return Response({"error": "Name required"}, status=400)

    if not data.get('email'):
        return Response({"error": "Email required"}, status=400)

    if not data.get('phone') or len(data.get('phone')) != 10:
        return Response({"error": "Valid phone required"}, status=400)

    if request.user.is_authenticated:
        data['user'] = request.user.id

    serializer = ContactDetailsSerializer(data=data)

    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Contact saved"}, status=201)

    return Response(serializer.errors, status=400)

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def payment_api(request):
    """
    Handle payment operations.
    GET: Return all payments
    POST: Create new payment
    """
    if request.method == 'GET':
        payments = Payment.objects.all().order_by('-created_at')
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        data = request.data.copy()

        # Validation
        if not data.get('booking_id'):
            return Response(
                {"error": "Booking ID is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not data.get('amount') or float(data.get('amount', 0)) <= 0:
            return Response(
                {"error": "Amount must be greater than 0"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not data.get('payment_method'):
            return Response(
                {"error": "Payment method is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Auto-generate transaction ID
        last_payment = Payment.objects.order_by('-id').first()
        if last_payment:
            # Extract number from last transaction_id (e.g., TXN1001 -> 1001)
            try:
                last_number = int(last_payment.transaction_id.replace('TXN', ''))
                new_number = last_number + 1
            except (ValueError, AttributeError):
                new_number = 1001
        else:
            new_number = 1001

        transaction_id = f"TXN{new_number}"
        data['transaction_id'] = transaction_id
        data['payment_status'] = 'Success'

        # Get user from request if authenticated, otherwise use a default user
        if request.user.is_authenticated:
            data['user'] = request.user.id
        else:
            # For demo purposes, get or create a default user
            default_user, created = User.objects.get_or_create(
                username='guest_user',
                defaults={'email': 'guest@example.com'}
            )
            data['user'] = default_user.id

        serializer = PaymentSerializer(data=data)
        if serializer.is_valid():
            try:
                payment = serializer.save()
                return Response({
                    "message": "Payment Successful",
                    "transaction_id": payment.transaction_id,
                    "payment_status": payment.payment_status
                }, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response(
                    {"error": f"Failed to process payment: {str(e)}"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([AllowAny])
def payment_detail(request, id):
    """
    Get single payment detail by ID
    """
    try:
        payment = Payment.objects.get(id=id)
        serializer = PaymentSerializer(payment)
        return Response(serializer.data)
    except Payment.DoesNotExist:
        return Response(
            {"error": "Payment not found"},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def get_bookings(request):
    """
    Get all bookings
    """
    try:
        bookings = Booking.objects.all().order_by('-id')
        from .serializers import BookingSerializer
        serializer = BookingSerializer(bookings, many=True)
        return Response(serializer.data)
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([AllowAny])
def get_booking_detail(request, id):
    """
    Get single booking detail by ID
    """
    try:
        booking = Booking.objects.get(id=id)
        from .serializers import BookingSerializer
        serializer = BookingSerializer(booking)
        return Response(serializer.data)
    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def final_booking(request):
    if request.method == 'GET':
        bookings = FinalBooking.objects.all().order_by('-booked_at')
        serializer = FinalBookingSerializer(bookings, many=True)
        return Response(serializer.data)

    data = request.data.copy()

    if not data.get('booking_id'):
        return Response({"error": "Booking ID is required"}, status=status.HTTP_400_BAD_REQUEST)

    if not data.get('transaction_id'):
        return Response({"error": "Transaction ID is required"}, status=status.HTTP_400_BAD_REQUEST)

    if not data.get('total_price') or float(data.get('total_price', 0)) <= 0:
        return Response({"error": "Total price must be greater than 0"}, status=status.HTTP_400_BAD_REQUEST)

    if not data.get('user') and request.user.is_authenticated:
        data['user'] = request.user.id
    elif not data.get('user'):
        # For demo purposes, get or create a default user
        default_user, created = User.objects.get_or_create(
            username='booking_user',
            defaults={'email': 'booking@example.com'}
        )
        data['user'] = default_user.id

    serializer = FinalBookingSerializer(data=data)
    if serializer.is_valid():
        try:
            booking = serializer.save()

            # Also create a Booking record for consistency
            user = User.objects.get(id=booking.user.id)
            
            # Parse selected seats
            seat_ids = data.get('seat_ids', [])
            raw_seats = data.get('selected_seats', '')
            selected_seat_numbers = []
            
            if not seat_ids and raw_seats:
                selected_seat_numbers = [seat.strip() for seat in raw_seats.split(',') if seat.strip()]

            # Get show from movie and theatre info if needed
            try:
                show_id = data.get('show_id')
                if show_id:
                    show = Show.objects.get(id=show_id)
                else:
                    # Try to find a show with the movie from movie_name
                    from django.db.models import Q
                    show = Show.objects.filter(movie__name=booking.movie_name).first()
                    if not show:
                        # Create a minimal show if needed (shouldn't happen in normal flow)
                        return Response({
                            "message": "Final Booking Saved Successfully",
                            "booking_id": booking.booking_id,
                            "warning": "Show not found for seat booking"
                        }, status=status.HTTP_201_CREATED)
            except Show.DoesNotExist:
                return Response({
                    "message": "Final Booking Saved Successfully",
                    "booking_id": booking.booking_id,
                    "warning": "Show not found"
                }, status=status.HTTP_201_CREATED)

            # Get seats
            if seat_ids:
                seats = Seat.objects.filter(id__in=seat_ids)
            elif selected_seat_numbers:
                seats = Seat.objects.filter(seat_number__in=selected_seat_numbers)
            else:
                seats = Seat.objects.none()

            if seats.exists():
                # Create Booking record
                booking_record = Booking.objects.create(
                    user_name=booking.user_name,
                    show=show,
                    total_price=int(booking.total_price)
                )
                
                # Add seats to booking
                booking_record.seats.set(seats)
                
                # Mark seats as booked
                seats.update(is_booked=True, booked_by=user, booking_id=booking.booking_id)

            return Response({
                "message": "Booking Saved Successfully",
                "booking_id": booking.booking_id
            }, status=status.HTTP_201_CREATED)
        except IntegrityError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def final_booking_detail(request, id):
    try:
        booking = FinalBooking.objects.get(id=id)
        serializer = FinalBookingSerializer(booking)
        return Response(serializer.data)
    except FinalBooking.DoesNotExist:
        return Response({"error": "Booking not found"}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([AllowAny])
def book_seats(request):
    try:
        data = request.data
        print("Book seats request data:", data)
        user_id = data.get('user')
        show_id = data.get('show_id')
        selected_seats = data.get('seat_ids', [])
        seat_numbers = data.get('seat_numbers', [])  # Fallback: seat numbers
        booking_id = data.get('booking_id')

        print(f"user_id: {user_id}, show_id: {show_id}, selected_seats: {selected_seats}, seat_numbers: {seat_numbers}, booking_id: {booking_id}")

        if not show_id or not booking_id or (not selected_seats and not seat_numbers):
            return Response({"error": "Missing required fields: show_id, booking_id, and either seat_ids or seat_numbers"}, status=status.HTTP_400_BAD_REQUEST)

        # Convert IDs to integers
        try:
            show_id = int(show_id)
            selected_seats = [int(seat_id) for seat_id in selected_seats] if selected_seats else []
            if user_id:
                user_id = int(user_id)
        except (ValueError, TypeError) as e:
            print(f"Error converting IDs to integers: {e}")
            return Response({"error": "Invalid ID format"}, status=status.HTTP_400_BAD_REQUEST)

        # Get or find user
        user = None
        if user_id:
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                print(f"User {user_id} not found, will use None for booking")
                user = None
        
        # Get show
        try:
            show = Show.objects.get(id=show_id)
        except Show.DoesNotExist as e:
            print(f"Show {show_id} not found: {e}")
            return Response({"error": f"Show {show_id} not found"}, status=status.HTTP_400_BAD_REQUEST)

        print(f"Processing booking: user={user}, show={show}")

        from django.db import transaction, DatabaseError
        import time

        # Try to book seats with retry logic for database locks
        max_retries = 3
        retry_count = 0
        
        while retry_count < max_retries:
            try:
                with transaction.atomic():
                    # Try to get seats by ID first, then fall back to seat_numbers
                    seats = None
                    if selected_seats:
                        seats = Seat.objects.filter(
                            id__in=selected_seats,
                            screen=show.screen
                        )
                        print(f"Lookup by IDs: found {seats.count()} seats out of {len(selected_seats)}")
                    
                    # If ID lookup failed or no IDs provided, try seat_numbers
                    if not seats or seats.count() != len(selected_seats):
                        if seat_numbers:
                            print(f"ID lookup incomplete, trying seat_numbers: {seat_numbers}")
                            seats = Seat.objects.filter(
                                seat_number__in=seat_numbers,
                                screen=show.screen
                            )
                            print(f"Lookup by seat_numbers: found {seats.count()} seats")
                        else:
                            print(f"Seat lookup failed: found {seats.count() if seats else 0} seats")
                            found_ids = set(seats.values_list('id', flat=True)) if seats else set()
                            requested_ids = set(selected_seats)
                            missing_ids = requested_ids - found_ids
                            return Response({"error": f"Seats not found. Missing IDs: {list(missing_ids)}"}, status=status.HTTP_400_BAD_REQUEST)

                    if seats.count() == 0:
                        return Response({"error": f"No seats found for the specified seat numbers: {seat_numbers}"}, status=status.HTTP_400_BAD_REQUEST)

                    expected_count = len(selected_seats) if selected_seats else len(seat_numbers)
                    if seats.count() != expected_count:
                        print(f"Seat count mismatch: found {seats.count()}, expected {expected_count}")
                        return Response({"error": f"Seat count mismatch: found {seats.count()}, expected {expected_count}"}, status=status.HTTP_400_BAD_REQUEST)

                    # Check if any are already booked
                    already_booked = seats.filter(is_booked=True)
                    if already_booked.exists():
                        booked_ids = list(already_booked.values_list('id', flat=True))
                        print(f"Some seats already booked: {booked_ids}")
                        return Response({"error": f"Some seats already booked: {booked_ids}"}, status=status.HTTP_400_BAD_REQUEST)

                    # Book the seats - update individually to reduce lock contention
                    for seat in seats:
                        seat.is_booked = True
                        seat.booked_by = user
                        seat.booking_id = booking_id
                        seat.save()
                    
                    print(f"✅ Successfully booked {seats.count()} seats")
                    return Response({"success": True, "message": f"Successfully booked {seats.count()} seats", "booking_id": booking_id}, status=status.HTTP_200_OK)
                    
            except DatabaseError as db_err:
                retry_count += 1
                error_str = str(db_err).lower()
                if "database is locked" in error_str or "lock" in error_str:
                    if retry_count < max_retries:
                        wait_time = 0.5 * retry_count
                        print(f"Database locked, retrying in {wait_time}s... ({retry_count}/{max_retries})")
                        time.sleep(wait_time)
                        continue
                    else:
                        print(f"❌ Database locked after {max_retries} retries")
                        return Response({"error": "Database is busy, please try again"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
                else:
                    print(f"❌ Database error: {db_err}")
                    raise
    except Exception as e:
        print(f"❌ Unexpected error in book_seats: {e}")
        import traceback
        traceback.print_exc()
        return Response({"error": f"Internal server error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)