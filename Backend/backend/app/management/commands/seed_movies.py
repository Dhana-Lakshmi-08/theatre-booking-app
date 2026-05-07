from django.core.management.base import BaseCommand
from app.models import Movie


class Command(BaseCommand):
    help = 'Seed database with movie data'

    def handle(self, *args, **options):
        movies_data = [
            {
                'id': 1,
                'name': 'Leo',
                'genre': 'Action/Thriller',
                'duration': '2h 44m',
                'rating': 8.7,
                'language': 'Tamil'
            },
            {
                'id': 2,
                'name': 'Vikram',
                'genre': 'Action',
                'duration': '2h 53m',
                'rating': 9.0,
                'language': 'Tamil'
            },
            {
                'id': 3,
                'name': 'Jailer',
                'genre': 'Action/Drama',
                'duration': '2h 48m',
                'rating': 8.5,
                'language': 'Tamil'
            },
            {
                'id': 4,
                'name': 'Master',
                'genre': 'Action',
                'duration': '2h 59m',
                'rating': 8.2,
                'language': 'Tamil'
            },
            {
                'id': 5,
                'name': 'Beast',
                'genre': 'Action/Comedy',
                'duration': '2h 35m',
                'rating': 7.8,
                'language': 'Tamil'
            },
            {
                'id': 6,
                'name': 'Thunivu',
                'genre': 'Action',
                'duration': '2h 26m',
                'rating': 8.0,
                'language': 'Tamil'
            },
            {
                'id': 7,
                'name': 'Varisu',
                'genre': 'Family/Drama',
                'duration': '2h 49m',
                'rating': 7.9,
                'language': 'Tamil'
            },
            {
                'id': 8,
                'name': 'Kanguva',
                'genre': 'Fantasy/Action',
                'duration': '2h 50m',
                'rating': 8.4,
                'language': 'Tamil'
            }
        ]

        for movie_data in movies_data:
            # Check if movie already exists
            if not Movie.objects.filter(id=movie_data['id']).exists():
                movie = Movie.objects.create(**movie_data)
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully created movie: {movie.name}')
                )
            else:
                # Update existing movie
                movie = Movie.objects.get(id=movie_data['id'])
                for key, value in movie_data.items():
                    if key != 'id':
                        setattr(movie, key, value)
                movie.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully updated movie: {movie.name}')
                )

        self.stdout.write(
            self.style.SUCCESS('All movies have been seeded/updated successfully!')
        )
