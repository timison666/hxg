"""
WSGI config for chess_card_room project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chess_card_room.settings')

application = get_wsgi_application()
