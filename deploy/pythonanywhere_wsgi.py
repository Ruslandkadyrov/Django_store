"""
WSGI-файл для PythonAnywhere.

Куда вставлять: Web -> ваш web app -> WSGI configuration file
(путь вида /var/www/USERNAME_pythonanywhere_com_wsgi.py).

Замените YOUR_USERNAME и YOUR_SECRET_KEY на свои значения.
Секрет можно сгенерировать командой:
    python -c "import secrets; print(secrets.token_urlsafe(50))"
"""

import os
import sys

# --- путь к проекту (каталог, где лежит manage.py) ---
project_home = '/home/YOUR_USERNAME/Django_store/store'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# --- production-настройки ---
os.environ['DJANGO_SETTINGS_MODULE'] = 'store.settings'
os.environ['DJANGO_DEBUG'] = '0'
os.environ['DJANGO_SECRET_KEY'] = 'YOUR_SECRET_KEY'
os.environ['DJANGO_ALLOWED_HOSTS'] = 'YOUR_USERNAME.pythonanywhere.com'
os.environ['DJANGO_CSRF_TRUSTED_ORIGINS'] = 'https://YOUR_USERNAME.pythonanywhere.com'

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
