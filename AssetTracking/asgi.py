"""
ASGI config for REnergy project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/3.1/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import login_validation.routing 
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'REnergy.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            login_validation.routing.websocket_urlpatterns  # Define `websocket_urlpatterns` in your app's routing.py
        )
    ),
})
