# 🎯 QUICK REFERENCE CARD

## Start Services

```bash
# Terminal 1 - Django Backend
cd Backend/backend
python manage.py runserver

# Terminal 2 - React Frontend
cd Frontend/frontend
npm start

# Open Browser
http://localhost:3000
```

---

## Django Admin Access

```
URL: http://127.0.0.1:8000/admin/

Create superuser:
python manage.py createsuperuser

Login with credentials you created
```

---

## API Endpoints at a Glance

| Purpose | Endpoint | Method |
|---------|----------|--------|
| Get all movies | `/api/movies/` | GET |
| Get shows for movie | `/api/shows/<movie_id>/` | GET |
| Get seats for show | `/api/seats/<show_id>/` | GET |
| Book seats | `/api/book-seats/` | POST |
| Save final booking | `/api/final-booking/` | POST |
| Get all bookings | `/api/bookings/` | GET |
| Get booking details | `/api/bookings/<id>/` | GET |
| Make payment | `/api/payment/` | POST |
| Get payments | `/api/payment/` | GET |

---

## Critical Frontend Data Structure

### Save in Seats.jsx
```javascript
const bookingData = {
  booking_id: 'UNIQUE_ID',
  show_id: parseInt(showId),           // ✅ MUST HAVE
  movie_name: 'Movie Name',
  selected_seats: ['A1', 'A2'],
  ticket_count: 2,
  total_price: 630,
  seat_details: [
    { id: 5, seat_number: 'A1', price: 300 },
    { id: 6, seat_number: 'A2', price: 300 }
  ]
};
```

### Send to Final Booking API
```javascript
POST /api/final-booking/ {
  user: userId,
  booking_id: bookingData.booking_id,
  transaction_id: 'TXN1001',          // From payment
  show_id: bookingData.show_id,       // ✅ MUST HAVE
  selected_seats: 'A1, A2',
  total_price: 630,
  // ... other fields
}
```

### Mark Seats as Booked
```javascript
POST /api/book-seats/ {
  user: userId,
  show_id: bookingData.show_id,       // ✅ MUST HAVE
  seat_ids: [5, 6],
  booking_id: bookingData.booking_id
}
```

---

## Expected Responses

### Success Responses
```json
// POST /api/final-booking/
{ "message": "Booking Saved Successfully", "booking_id": "BK123" }

// POST /api/book-seats/
{ "success": true, "message": "Successfully booked 2 seats", "booking_id": "BK123" }

// GET /api/bookings/
[
  {
    "id": 1,
    "user_name": "John",
    "show": {...},
    "seats": [...],
    "total_price": 630
  }
]
```

### Error Responses
```json
// Missing show_id
{ "error": "Missing required fields: show_id, booking_id..." }

// Seats already booked
{ "error": "Some seats already booked: [5, 6]" }

// Invalid seat numbers
{ "error": "No seats found for the specified seat numbers" }
```

---

## Database Schema - Key Tables

```sql
-- Movies
CREATE TABLE Movie (
  id INTEGER PRIMARY KEY,
  name VARCHAR(100),
  genre VARCHAR(100),
  duration VARCHAR(20),
  rating FLOAT,
  language VARCHAR(50)
);

-- Shows
CREATE TABLE Show (
  id INTEGER PRIMARY KEY,
  movie_id INTEGER,
  screen_id INTEGER,
  time DATETIME
);

-- Seats
CREATE TABLE Seat (
  id INTEGER PRIMARY KEY,
  screen_id INTEGER,
  seat_number VARCHAR(10),
  seat_type VARCHAR(20),
  price INTEGER,
  is_booked BOOLEAN,              -- ✅ Marked TRUE on booking
  booked_by_id INTEGER,           -- ✅ User ID
  booking_id VARCHAR(30)          -- ✅ Booking reference
);

-- Bookings
CREATE TABLE Booking (
  id INTEGER PRIMARY KEY,
  user_name VARCHAR(100),
  show_id INTEGER,
  total_price INTEGER
);
-- ManyToMany: Booking.seats ↔ Seat

-- FinalBooking
CREATE TABLE FinalBooking (
  id INTEGER PRIMARY KEY,
  booking_id VARCHAR(30) UNIQUE,
  transaction_id VARCHAR(30) UNIQUE,
  movie_name VARCHAR(100),
  theatre_name VARCHAR(150),
  show_date DATE,
  show_time TIME,
  selected_seats VARCHAR(200),
  ticket_count INTEGER,
  total_price DECIMAL,
  user_name VARCHAR(100),
  user_email VARCHAR(254),
  user_phone VARCHAR(15),
  payment_status VARCHAR(20),
  booked_at DATETIME
);

-- Payments
CREATE TABLE Payment (
  id INTEGER PRIMARY KEY,
  booking_id VARCHAR(30),
  transaction_id VARCHAR(30) UNIQUE,
  amount DECIMAL,
  payment_method VARCHAR(50),
  payment_status VARCHAR(20),
  created_at DATETIME
);
```

---

## Admin Panel Shortcuts

```
Seats: http://127.0.0.1:8000/admin/app/seat/
       Filter by: screen, seat_type, is_booked
       Search: seat_number

Shows: http://127.0.0.1:8000/admin/app/show/
       Filter by: movie, theatre, time
       Search: movie name, screen name

Bookings: http://127.0.0.1:8000/admin/app/booking/
          Filter by: show, movie
          Search: user_name, movie name

FinalBookings: http://127.0.0.1:8000/admin/app/finalbooking/
               Filter by: show_date, payment_status, booked_at
               Search: booking_id, transaction_id, user name

Payments: http://127.0.0.1:8000/admin/app/payment/
          Filter by: payment_status, payment_method, created_at
          Search: transaction_id, booking_id, movie_name
```

---

## Debugging Commands

```bash
# Check if migrations applied
python manage.py showmigrations app

# See database contents
python manage.py shell
>>> from app.models import *
>>> Seat.objects.filter(is_booked=True)
>>> Booking.objects.all()
>>> FinalBooking.objects.all()
>>> Payment.objects.all()

# Clear all data (be careful!)
python manage.py flush

# Create test superuser
python manage.py createsuperuser

# Seed movies again
python manage.py seed_movies
```

---

## Browser Console Debugging

```javascript
// Check localStorage
console.log(JSON.parse(localStorage.getItem('bookingData')));
console.log(JSON.parse(localStorage.getItem('paymentResponse')));

// Check API response
fetch('http://127.0.0.1:8000/api/movies/')
  .then(r => r.json())
  .then(d => console.log(d));

// Check specific booking
fetch('http://127.0.0.1:8000/api/bookings/1/')
  .then(r => r.json())
  .then(d => console.log(d));
```

---

## Files Quick Reference

| File | Purpose | Modified |
|------|---------|----------|
| admin.py | Django admin interfaces | ✅ Updated |
| serializers.py | API response formatting | ✅ Updated |
| views.py | API logic | ✅ Updated |
| urls.py | API routes | ✅ Updated |
| models.py | Database schemas | ✅ Reviewed |
| Shows.jsx | Show selection UI | ✅ Updated |
| Seats.jsx | Seat selection UI | ✅ Verified |
| Success.jsx | Booking confirmation | ✅ Updated |
| Payment.jsx | Payment UI | ✅ Verified |

---

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| "Booking ID is required" | Ensure show_id sent from frontend |
| Seats don't mark booked | Check show_id in book-seats payload |
| No data in admin | Check POST requests reach backend |
| CORS error | Verify CORS settings in Django |
| 404 on API | Check URL and Django server running |
| Database locked | Wait or use PostgreSQL (not SQLite) |

---

## One-Command Testing

```bash
# From project root, test everything works:
cd Backend/backend && python manage.py runserver &
cd ../../../Frontend/frontend && npm start &
# Then go to http://localhost:3000 and do a test booking
# Check http://127.0.0.1:8000/admin/app/finalbooking/
```

---

## Key Metrics to Watch

✅ Booking ID - Should be unique for each booking  
✅ Transaction ID - Should match payment record  
✅ is_booked - Should be TRUE after booking  
✅ booked_by - Should show user who booked  
✅ seat_details - Should have IDs for each seat  
✅ show_id - Should link to correct show  

---

**Last Updated:** April 27, 2026  
**Status:** ✅ PRODUCTION READY
