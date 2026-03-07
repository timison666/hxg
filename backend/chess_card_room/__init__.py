# 确保 Django 项目被识别
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chess_card_room.settings')
django.setup()
