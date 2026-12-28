"""
WSGI config for core project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/wsgi/
"""

import os
# from pathlib import Path
# from dotenv import load_dotenv

# load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from django.core.wsgi import get_wsgi_application

# settings_module = (
#     "core.production"
#     if os.getenv("WEBSITE_HOSTNAME")
#     else "core.settings"
# )

# os.environ.setdefault('DJANGO_SETTINGS_MODULE', settings_module)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')

application = get_wsgi_application()

