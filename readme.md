- python manage.py collectstatic --noinput
- gunicorn features_detect.wsgi:application --bind 0.0.0.0:8000 --workers 3<br>
При старте нужно передать переменную окуружения "SECRET_KEY".