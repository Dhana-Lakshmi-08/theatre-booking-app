# Frontend API Integration Guide

## 🎯 Important: Always Include these Fields in Booking Data

### **1. When Selecting Seats (Seats.jsx)**
```javascript
// Store in localStorage with show_id
const bookingData = {
  booking_id: 'UNIQUE_ID',
  show_id: parseInt(showId),           // ✅ CRITICAL!
  movie_name: 'Leo',
  theatre_name: 'Galaxy Cinema',
  show_date: '2026-04-11',
  show_time: '7:00 PM',
  selected_seats: ['A1', 'A2'],        // Seat numbers
  ticket_count: 2,
  total_price: 630,
  seat_details: [                      // Include ID for each seat
    { id: 5, seat_number: 'A1', price: 300, seat_type: 'Gold' },
    { id: 6, seat_number: 'A2', price: 300, seat_type: 'Gold' }
  ]
};

localStorage.setItem('bookingData', JSON.stringify(bookingData));
```

### **2. When Completing Payment (Payment.jsx)**
```javascript
// POST to /api/payment/
const paymentPayload = {
  booking_id: bookingData.booking_id,
  user_name: bookingData.user_name,
  user_email: bookingData.user_email,
  amount: bookingData.total_price,
  payment_method: selectedPaymentMethod,
  payment_status: 'Success'
};

// Response includes transaction_id
// Save it: localStorage.setItem('paymentResponse', JSON.stringify(response.data));
```

### **3. When Saving Booking (Success.jsx)**
```javascript
// Step 1: POST to /api/final-booking/
const finalBookingPayload = {
  user: userId,                        // User ID from localStorage
  booking_id: bookingData.booking_id,
  transaction_id: paymentResponse.transaction_id,  // From payment
  movie_name: bookingData.movie_name,
  theatre_name: bookingData.theatre_name,
  show_date: bookingData.show_date,
  show_time: bookingData.show_time,
  selected_seats: bookingData.selected_seats.join(','),  // Comma-separated
  ticket_count: bookingData.ticket_count,
  ticket_price: bookingData.ticket_price,
  convenience_fee: bookingData.convenience_fee,
  total_price: bookingData.total_price,
  user_name: bookingData.user_name,
  user_email: bookingData.user_email,
  user_phone: bookingData.user_phone,
  payment_method: paymentResponse.payment_method,
  payment_status: 'Success',
  show_id: bookingData.show_id          // ✅ Needed to create Booking record
};

// Step 2: POST to /api/book-seats/
const bookSeatsPayload = {
  user: userId,
  show_id: bookingData.show_id,         // ✅ CRITICAL!
  seat_ids: bookingData.seat_details.map(s => s.id),
  seat_numbers: bookingData.seat_details.map(s => s.seat_number),
  booking_id: bookingData.booking_id
};
```

---

## 🔌 API Endpoints Checklist

| Endpoint | Method | Input | Output | When to Call |
|----------|--------|-------|--------|--------------|
| `/api/movies/` | GET | - | Movie list | Home page load |
| `/api/shows/<movie_id>/` | GET | movie_id | Show list | When movie selected |
| `/api/seats/<show_id>/` | GET | show_id | Seat list | When show selected |
| `/api/book-seats/` | POST | show_id, seat_ids | success | After payment (step 2) |
| `/api/payment/` | POST | booking_id, amount | transaction_id | On payment button click |
| `/api/contact/` | POST | full_name, email, phone | saved message | Contact details form |
| `/api/final-booking/` | POST | booking_id, transaction_id | booking_id | After payment (step 1) |
| `/api/bookings/` | GET | - | All bookings | Admin/Dashboard |

---

## ❌ Common Mistakes to Avoid

### ❌ DON'T: Forget show_id
```javascript
// WRONG - No show_id
const bookingData = {
  booking_id: 'BK123',
  movie_name: 'Leo',
  selected_seats: ['A1']
};

// RIGHT - Include show_id
const bookingData = {
  booking_id: 'BK123',
  show_id: 5,  // ✅
  movie_name: 'Leo',
  selected_seats: ['A1']
};
```

### ❌ DON'T: Skip seat_details with IDs
```javascript
// WRONG - No seat IDs
selected_seats: ['A1', 'A2']

// RIGHT - Include full seat details
seat_details: [
  { id: 5, seat_number: 'A1', price: 300 },
  { id: 6, seat_number: 'A2', price: 300 }
]
```

### ❌ DON'T: Skip transaction_id
```javascript
// WRONG - No transaction_id
const payload = {
  booking_id: 'BK123',
  movie_name: 'Leo'
};

// RIGHT - Always include transaction_id
const payload = {
  booking_id: 'BK123',
  transaction_id: 'TXN1001',  // ✅
  movie_name: 'Leo'
};
```

---

## ✅ Correct Flow Verification

### **Step 1: Seats Selected**
```javascript
console.log('Booking Data Saved:', bookingData);
// Should show: booking_id, show_id, movie_name, selected_seats, seat_details
```

### **Step 2: Payment Done**
```javascript
console.log('Payment Response:', paymentResponse);
// Should show: transaction_id, payment_status
```

### **Step 3: Final Booking Saved**
```javascript
console.log('Final Booking Payload:', finalBookingPayload);
// Should include: show_id, transaction_id, selected_seats
```

### **Step 4: Seats Marked Booked**
```javascript
console.log('Book Seats Payload:', bookSeatsPayload);
// Should have: show_id, seat_ids (array), booking_id
```

---

## 🔍 How to Debug

### **Check localStorage**
```javascript
// In browser console
console.log(JSON.parse(localStorage.getItem('bookingData')));
console.log(JSON.parse(localStorage.getItem('paymentResponse')));
```

### **Check Network Requests**
```
Open DevTools > Network tab
Look for POST requests to /api/final-booking/ and /api/book-seats/
Check status code (201 = success, 400 = bad request)
Check response body for error messages
```

### **Check Django Backend**
```bash
# In Django server terminal, look for:
✅ "Saving final booking:"
✅ "Successfully booked X seats"
❌ "Unknown column" errors
❌ "Booking ID is required"
```

### **Check Django Admin**
```
Go to http://127.0.0.1:8000/admin/
Login
Navigate to:
  - Final Bookings → Should show recent bookings
  - Bookings → Should show linked seats
  - Seats → Should show is_booked=True for selected seats
  - Payments → Should show transaction records
```

---

## 📝 Response Format Examples

### **GET /api/shows/1/** (Get shows for movie 1)
```json
[
  {
    "id": 3,
    "movie": 1,
    "screen": 2,
    "time": "2026-04-11T19:00:00Z"
  }
]
```

### **GET /api/seats/3/** (Get seats for show 3)
```json
[
  {
    "id": 5,
    "screen": 2,
    "seat_number": "A1",
    "seat_type": "Gold",
    "price": 300,
    "is_booked": false,
    "booked_by": null,
    "booking_id": null
  },
  {
    "id": 6,
    "screen": 2,
    "seat_number": "A2",
    "seat_type": "Gold",
    "price": 300,
    "is_booked": false,
    "booked_by": null,
    "booking_id": null
  }
]
```

### **POST /api/final-booking/** (Response)
```json
{
  "message": "Booking Saved Successfully",
  "booking_id": "BK2P8F9Q1K"
}
```

### **POST /api/book-seats/** (Response)
```json
{
  "success": true,
  "message": "Successfully booked 2 seats",
  "booking_id": "BK2P8F9Q1K"
}
```

---

## 🚀 Quick Start for Developers

1. **Understand the 4-step flow:**
   - User selects seats → Save to localStorage with show_id
   - User pays → Get transaction_id from /api/payment/
   - User sees success → POST to /api/final-booking/ with transaction_id
   - Confirm booking → POST to /api/book-seats/ to mark seats as booked

2. **Always include show_id:**
   - In bookingData (step 1)
   - In final-booking payload (step 3)
   - In book-seats payload (step 4)

3. **Map seat data with IDs:**
   - Fetch seats from `/api/seats/<show_id>/`
   - Each seat has `id` field
   - Store `seat_details` with id + seat_number for each selected seat

4. **Test in Django Admin:**
   - Create a test booking through UI
   - Go to http://127.0.0.1:8000/admin/
   - Verify in Bookings, Seats, and FinalBooking models

---

## 💡 Tips & Tricks

### **Generate Unique Booking ID**
```javascript
const generateUniqueBookingId = () => {
  const timestamp = Date.now().toString(36);
  const randomPart = Math.random().toString(36).substr(2, 6);
  return `BK${timestamp}${randomPart}`.toUpperCase();
};
```

### **Format Time from API**
```javascript
// If time is ISO format: "2026-04-11T19:00:00Z"
const formatTime = (isoTime) => {
  if (isoTime && isoTime.includes('T')) {
    return new Date(isoTime).toLocaleTimeString('en-US', { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  }
  return isoTime;
};
```

### **Parse Seat Numbers from String**
```javascript
// Convert "A1, A2, A3" back to array
const selectedSeats = seatString.split(',').map(s => s.trim());
```

---

**For any issues, check console logs and Django server output first! 🔍**
