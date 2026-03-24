# myapp/routing.py
from django.urls import path
from . import consumers  # Import your consumer

websocket_urlpatterns = [
    path('ws/some_path/', consumers.YourConsumer.as_asgi()),  # Adjust the path and consumer
]