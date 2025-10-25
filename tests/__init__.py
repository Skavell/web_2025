# Tests module
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kinoteka.settings')
django.setup()

pytest_plugins = ['django']

