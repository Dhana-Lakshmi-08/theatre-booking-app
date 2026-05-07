from django.core.management.base import BaseCommand
from django.utils import timezone
from app.models import Theatre, Screen, Movie, Show
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Seed shows into the database'

    def handle(self, *args, **options):
        # Create theatres
        theatres = [
            {'name': 'Galaxy Cinema', 'location': 'Downtown'},
            {'name': 'Starplex Mall', 'location': 'Mall Road'},
            {'name': 'Grand Cinemas', 'location': 'Central Plaza'},
        ]
        
        theatre_objs = {}
        for theatre_data in theatres:
            theatre, created = Theatre.objects.get_or_create(
                name=theatre_data['name'],
                defaults={'location': theatre_data['location']}
            )
            theatre_objs[theatre_data['name']] = theatre
            if created:
                self.stdout.write(f"✓ Created theatre: {theatre.name}")
            else:
                self.stdout.write(f"✓ Theatre exists: {theatre.name}")

        # Create screens for each theatre
        screens_config = [
            {'theatre': 'Galaxy Cinema', 'screens': ['Screen 1', 'Screen 2']},
            {'theatre': 'Starplex Mall', 'screens': ['Screen 1', 'Screen 2', 'Screen 3']},
            {'theatre': 'Grand Cinemas', 'screens': ['Screen 1']},
        ]
        
        screen_objs = {}
        for config in screens_config:
            theatre = theatre_objs[config['theatre']]
            for screen_name in config['screens']:
                screen, created = Screen.objects.get_or_create(
                    theatre=theatre,
                    name=screen_name
                )
                screen_objs[f"{config['theatre']}-{screen_name}"] = screen
                if created:
                    self.stdout.write(f"✓ Created screen: {theatre.name} - {screen_name}")

        # Get all movies
        movies = Movie.objects.all()
        self.stdout.write(f"\nFound {movies.count()} movies")

        # Create shows
        base_time = timezone.now().replace(hour=10, minute=0, second=0, microsecond=0)
        show_times = ['10:00 AM', '2:00 PM', '6:00 PM', '9:30 PM']
        
        shows_created = 0
        show_count = 0
        
        for movie in movies:
            for theatre_name, theatre in theatre_objs.items():
                # Get screens for this theatre
                screens = Screen.objects.filter(theatre=theatre)
                for screen in screens:
                    # Create 2 shows per day for each screen
                    for idx, show_time_str in enumerate(show_times[:2]):
                        show_datetime = base_time + timedelta(hours=idx * 4)
                        
                        show, created = Show.objects.get_or_create(
                            movie=movie,
                            screen=screen,
                            time=show_datetime,
                            defaults={}
                        )
                        
                        if created:
                            shows_created += 1
                            self.stdout.write(
                                f"✓ Created show: {movie.name} at {theatre_name} "
                                f"{screen.name} ({show_time_str})"
                            )
                        show_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"\n✓ All shows created! "
                f"Created {shows_created} new shows, "
                f"Total shows: {Show.objects.count()}"
            )
        )
