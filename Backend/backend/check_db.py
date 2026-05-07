#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from app.models import Show, Movie, Screen, Theatre

print(f"Total Shows in DB: {Show.objects.count()}")
print(f"Total Movies in DB: {Movie.objects.count()}")
print(f"Total Screens in DB: {Screen.objects.count()}")
print(f"Total Theatres in DB: {Theatre.objects.count()}")

if Movie.objects.count() > 0:
    print("\nMovies:")
    for movie in Movie.objects.all():
        print(f"  ID: {movie.id}, Name: {movie.name}")

if Screen.objects.count() > 0:
    print("\nScreens:")
    for screen in Screen.objects.all():
        print(f"  ID: {screen.id}, Name: {screen.name}, Theatre: {screen.theatre_id}")

if Show.objects.count() > 0:
    print("\nShows:")
    for show in Show.objects.all():
        print(f"  ID: {show.id}, Movie: {show.movie_id}, Screen: {show.screen_id}, Time: {show.time}")
else:
    print("\n⚠️ NO SHOWS IN DATABASE!")
