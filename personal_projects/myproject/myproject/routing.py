# myproject/routing.py
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.core.asgi import get_asgi_application  # Import this
from web_chat_app import routing as app_routing  # Adjust to your app name

application = ProtocolTypeRouter({
    "http": get_asgi_application(),  # Handle HTTP requests
    "websocket": AuthMiddlewareStack(
        URLRouter(
            app_routing.websocket_urlpatterns  # Your WebSocket URL patterns
        )
    ),
})