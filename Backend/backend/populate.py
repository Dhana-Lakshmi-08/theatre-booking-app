import os
import django
import sys

# Add the project directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from app.models import Theatre, Screen, Movie, Show, Seat
from django.utils import timezone

def create_data():
    # Create theatre
    theatre, created = Theatre.objects.get_or_create(name='Galaxy Cinema', location='Chennai')

    # Create 4 screens
    screens = []
    for i in range(1, 5):
        screen, created = Screen.objects.get_or_create(theatre=theatre, name=f'Screen {i}')
        screens.append(screen)

    # Create movie
    movie, created = Movie.objects.get_or_create(name='Test Movie', duration=120)

    # Create 4 shows (one for each screen)
    shows = []
    for i, screen in enumerate(screens, 1):
        show, created = Show.objects.get_or_create(
            id=i,
            defaults={
                'movie': movie,
                'screen': screen,
                'time': timezone.now()
            }
        )
        shows.append(show)
        print(f'Show {i} created/retrieved')

    # Create seats for each screen
    for screen in screens:
        if Seat.objects.filter(screen=screen).count() == 0:
            rows = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']
            cols = 15
            for row in rows:
                for col in range(1, cols+1):
                    seat_type = 'Economy' if row <= 'B' else 'Regular' if row <= 'G' else 'Premium'
                    price = 150 if seat_type == 'Economy' else 200 if seat_type == 'Regular' else 300
                    Seat.objects.create(
                        screen=screen,
                        seat_number=f'{row}{col}',
                        seat_type=seat_type,
                        price=price,
                        is_booked=False
                    )
            print(f'Seats created for {screen.name}')
        else:
            print(f'Seats already exist for {screen.name}')

    print('All shows and seats created successfully')

if __name__ == '__main__':
    create_data()