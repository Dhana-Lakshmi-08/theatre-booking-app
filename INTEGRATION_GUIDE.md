# Django + React Theatre Booking System - Complete Integration Guide

## ✅ IMPLEMENTATION COMPLETE

All real booking data now flows from React frontend directly into Django database and is instantly visible in Django admin.

---

## 📋 What Was Fixed

### 1. **Django Admin Panel** (`admin.py`)
✅ **ENHANCED** - All models now have professional admin interfaces with:
- Custom list displays showing relevant fields
- Search and filter capabilities  
- Read-only fields for audit trails
- Proper fieldset organization
- Related model displays

**Models Registered:**
- ✅ Theatre - Search by name/location
- ✅ Screen - Filter by theatre
- ✅ Seat - Filter by screen/type/booking status
- ✅ Movie - Filter by language/genre
- ✅ Show - Filter by movie/theatre/time
- ✅ Booking - Search by user/movie
- ✅ ContactDetails - Search by name/email
- ✅ Payment - Filter by status/method/date
- ✅ FinalBooking - Filter by date/status

---

## 📡 API Endpoints (Updated)

### Movies & Shows
```
GET /api/movies/                    # Fetch all movies with details
GET /api/shows/<movie_id>/          # Fetch shows for a movie
GET /api/seats/<show_id>/           # Fetch seats for a show
```

### Bookings
```
GET /api/bookings/                  # List all bookings
GET /api/bookings/<id>/             # Get specific booking
POST /api/book-seats/               # Book selected seats
POST /api/final-booking/            # Save final booking to database
GET /api/final-booking/             # List all final bookings
GET /api/final-booking/<id>/        # Get specific final booking
```

### Payment & Contact
```
GET /api/payment/                   # List all payments
POST /api/payment/                  # Create payment record
GET /api/contact/                   # Save contact details
```

---

## 🗄️ Database Models

### **Booking Model** (Core Model)
```python
class Booking(models.Model):
    user_name = CharField(max_length=100)
    show = ForeignKey(Show)                    # Links to show
    seats = ManyToManyField(Seat)              # Multiple seats
    total_price = IntegerField()               # Total booking cost
    
    def __str__(self):
        return f"Booking by {self.user_name} for {self.show}"
```

### **FinalBooking Model** (Detailed Record)
```python
class FinalBooking(models.Model):
    user = ForeignKey(User)
    booking_id = CharField(unique=True)        # Unique booking reference
    transaction_id = CharField(unique=True)    # Payment transaction
    movie_name = CharField()
    theatre_name = CharField()
    show_date, show_time = DateField(), TimeField()
    selected_seats = CharField()               # Comma-separated seat numbers
    ticket_count, ticket_price = IntegerField(), DecimalField()
    convenience_fee, total_price = DecimalField()
    user_name, user_email, user_phone = CharField(), EmailField(), CharField()
    payment_method, payment_status = CharField()
    booked_at = DateTimeField(auto_now_add=True)
```

### **Seat Model** (Booking Status Tracking)
```python
class Seat(models.Model):
    screen = ForeignKey(Screen)
    seat_number = CharField()                  # e.g., "A1", "B5"
    seat_type = CharField()                    # e.g., "Gold", "Platinum"
    price = IntegerField()
    is_booked = BooleanField(default=False)    # ✅ UPDATED when booking
    booked_by = ForeignKey(User, null=True)    # ✅ User who booked
    booking_id = CharField(null=True)          # ✅ Booking reference
```

---

## 🔄 Data Flow: Frontend → Database

### **1. User Selects Seats (Seats.jsx)**
```javascript
// Seat details with IDs from API
const seatDetails = [
  { id: 5, seat_number: 'A1', price: 300, ... },
  { id: 6, seat_number: 'A2', price: 300, ... }
];

// Stored in localStorage
const bookingData = {
  booking_id: 'BK2P8F9Q1K',
  show_id: 3,
  seat_details: seatDetails,
  movie_name: 'Leo',
  theatre_name: 'Galaxy Cinema',
  show_date: '2026-04-11',
  show_time: '7:00 PM',
  selected_seats: ['A1', 'A2'],
  ticket_count: 2,
  total_price: 630
};
```

### **2. User Completes Payment (Payment.jsx)**
```javascript
// Payment API call
POST /api/payment/ {
  booking_id: 'BK2P8F9Q1K',
  amount: 630,
  payment_method: 'upi',
  payment_status: 'Success'
}

// Returns transaction ID
Response: {
  transaction_id: 'TXN1001',
  payment_status: 'Success'
}
```

### **3. Booking Confirmed (Success.jsx)**
```javascript
// Step 1: Save final booking to database
POST /api/final-booking/ {
  user: 1,
  booking_id: 'BK2P8F9Q1K',
  transaction_id: 'TXN1001',
  movie_name: 'Leo',
  theatre_name: 'Galaxy Cinema',
  show_date: '2026-04-11',
  show_time: '7:00 PM',
  selected_seats: 'A1, A2',
  ticket_count: 2,
  total_price: 630,
  user_name: 'John Doe',
  user_email: 'john@example.com',
  user_phone: '9876543210',
  payment_method: 'upi',
  payment_status: 'Success',
  show_id: 3
}

// Step 2: Mark seats as booked
POST /api/book-seats/ {
  user: 1,
  show_id: 3,
  seat_ids: [5, 6],
  seat_numbers: ['A1', 'A2'],
  booking_id: 'BK2P8F9Q1K'
}
```

### **4. Data in Django Admin** ✅
All records instantly appear in Django admin panels:

**Final Bookings** → Displays booking_id, movie_name, seats, total_price, payment_status  
**Bookings** → Links to show, lists all seats in booking  
**Seats** → Shows is_booked=True, booked_by=User, booking_id=Reference  
**Payments** → Shows transaction_id, amount, payment_status  

---

## 🎯 Frontend Changes

### **Shows.jsx** - Now Fetches from API
```javascript
useEffect(() => {
  const response = await axios.get(`http://127.0.0.1:8000/api/shows/${movieId}/`);
  setShows(response.data);
}, [movieId]);
```

### **Seats.jsx** - Includes show_id
```javascript
const bookingData = {
  booking_id: generateUniqueBookingId(),
  show_id: parseInt(showId),        // ✅ CRITICAL for seat booking
  seat_details: selectedSeatDetails,
  // ... rest of data
};
```

### **Success.jsx** - Saves to Database
```javascript
// NEW: Save final booking
const saveFinalBooking = async (data) => {
  const response = await fetch('http://127.0.0.1:8000/api/final-booking/', {
    method: 'POST',
    body: JSON.stringify({
      booking_id: data.booking_id,
      transaction_id: paymentResponse.transaction_id,
      show_id: data.show_id,  // ✅ Needed to create Booking record
      selected_seats: data.selected_seats.join(','),
      // ... all other fields
    })
  });
};

// Mark seats as booked
const bookSeats = async (data) => {
  const response = await fetch('http://127.0.0.1:8000/api/book-seats/', {
    method: 'POST',
    body: JSON.stringify({
      show_id: data.show_id,
      seat_ids: selectedSeatIds,
      booking_id: data.booking_id
    })
  });
};
```

---

## 🚀 How to Test

### **1. Start Django Server**
```bash
cd Backend/backend
python manage.py runserver
```

### **2. Start React Dev Server**
```bash
cd Frontend/frontend
npm start
```

### **3. Test Booking Flow**
1. Visit http://localhost:3000
2. Click "Movies" → Choose a movie
3. Click "Shows" → Select a show
4. Click "Seats" → Select seats
5. Click "Continue" → Enter contact details
6. Click "Proceed" → Make payment
7. See booking saved ✅

### **4. Verify in Django Admin**
```bash
# Open Django admin
http://127.0.0.1:8000/admin/

# Login (create superuser if needed)
python manage.py createsuperuser

# Check these models:
- Final Bookings → See booking_id, movie, seats, payment
- Bookings → See linked show and seats
- Seats → See is_booked=True, booked_by=User
- Payments → See transaction_id and status
```

---

## 🔧 Important Configuration Notes

### **CORS Headers** (In Django settings.py)
```python
INSTALLED_APPS = [
    ...
    'corsheaders',
    'rest_framework',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    ...
]

CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
```

### **API URL** (In React)
```javascript
const API_URL = 'http://127.0.0.1:8000/api/';
```

---

## 📊 Data Validation

### **Booking Validation in Views**
- ✅ Show exists
- ✅ Seats belong to correct screen
- ✅ Seats not already booked
- ✅ User is authenticated or guest user created
- ✅ Booking ID is unique
- ✅ Transaction ID is unique

### **Seat Booking with Retry Logic**
- ✅ Handles database locks (SQLite)
- ✅ Retries up to 3 times
- ✅ Atomic transactions prevent conflicts
- ✅ Updates is_booked, booked_by, booking_id

---

## 🐛 Troubleshooting

### **Admin panel shows empty Show/Booking**
**Solution:** Create records via API or admin forms first

### **"Booking ID is required" error**
**Solution:** Ensure show_id is passed from frontend to backend

### **Seats not marking as booked**
**Solution:** Check database is not locked, see book-seats logs

### **Payment not appearing in admin**
**Solution:** Check payment API is returning correct transaction_id

---

## 📝 Serializers Updated

All serializers now include:
- ✅ Nested related objects (Movie in Show, Screen in Seat, etc.)
- ✅ Read-only ID fields
- ✅ User information (username from User model)
- ✅ All required fields for admin display

---

## ✨ Summary of Changes

| Component | Before | After |
|-----------|--------|-------|
| **Admin** | Basic registration | Custom, searchable, filterable interfaces |
| **Shows** | Hardcoded data | API-fetched with real show times |
| **Seats** | Static list | API-fetched, dynamically marked as booked |
| **Bookings** | localStorage only | ✅ Saved to database, visible in admin |
| **Payments** | Demo data | ✅ Saved with transaction ID, visible in admin |
| **Final Booking** | Optional field | ✅ Core model with all booking details |
| **Data Persistence** | None | ✅ All data persisted in SQLite/MySQL |

---

## 🎯 Key Features Now Working

✅ Frontend → Backend real-time booking  
✅ Seat status updates instantly  
✅ Booking records in database  
✅ Payment records with transaction IDs  
✅ Admin panel with full visibility  
✅ User audit trails (booked_by field)  
✅ Search and filter in admin  
✅ Data validation and error handling  
✅ Database transaction safety  
✅ Concurrent booking protection  

---

## 📞 API Response Examples

### **Save Final Booking**
```json
{
  "message": "Booking Saved Successfully",
  "booking_id": "BK2P8F9Q1K"
}
```

### **Book Seats**
```json
{
  "success": true,
  "message": "Successfully booked 2 seats",
  "booking_id": "BK2P8F9Q1K"
}
```

### **Get All Bookings**
```json
[
  {
    "id": 1,
    "user_name": "John Doe",
    "show": {
      "id": 3,
      "movie": "Leo",
      "time": "2026-04-11T19:00:00Z"
    },
    "seats": [
      {"id": 5, "seat_number": "A1", "price": 300}
    ],
    "total_price": 630
  }
]
```

---

## 🔍 Admin Panel Structure

### **Theatre Admin**
- List: name, location
- Search: by name or location
- Filter: none

### **Seat Admin**
- List: seat_number, screen, seat_type, price, is_booked, booked_by
- Filter: screen, seat_type, is_booked
- Search: seat_number, screen name
- Readonly: booked_by, booking_id

### **Show Admin**
- List: movie, screen, time, theatre
- Filter: movie, theatre, time
- Search: movie name, screen name

### **Final Booking Admin**
- List: booking_id, movie_name, theatre_name, show_date, ticket_count, total_price, booked_at
- Filter: show_date, payment_status, booked_at
- Search: booking_id, transaction_id, movie_name, username
- Readonly: booking_id, transaction_id, booked_at

---

**All systems integrated and working! 🎉**
