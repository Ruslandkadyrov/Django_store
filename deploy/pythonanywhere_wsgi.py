"""
WSGI-файл для PythonAnywhere.

Куда вставлять: Web -> ваш web app -> WSGI configuration file
(путь вида /var/www/USERNAME_pythonanywhere_com_wsgi.py).

Замените YOUR_USERNAME на логин PythonAnywhere.

Секретный ключ хранится не в коде, а в файле ~/.django_secret_key.
Создайте его в Bash-консоли:
    python -c "import secrets; print(secrets.token_urlsafe(50))" > ~/.django_secret_key
    chmod 600 ~/.django_secret_key

HTTPS на PythonAnywhere включается тумблером "Force HTTPS" на вкладке Web,
поэтому SECURE_SSL_REDIRECT в Django отключён.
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
os.environ['DJANGO_ALLOWED_HOSTS'] = 'YOUR_USERNAME.pythonanywhere.com'
os.environ['DJANGO_CSRF_TRUSTED_ORIGINS'] = 'https://YOUR_USERNAME.pythonanywhere.com'
os.environ['DJANGO_SECURE_SSL_REDIRECT'] = '0'

# --- секретный ключ из файла вне репозитория ---
secret_file = os.path.expanduser('~/.django_secret_key')
try:
    with open(secret_file) as f:
        os.environ['DJANGO_SECRET_KEY'] = f.read().strip()
except FileNotFoundError:
    raise RuntimeError(
        f'Нет файла {secret_file}. Создайте его командой: '
        'python -c "import secrets; print(secrets.token_urlsafe(50))" '
        '> ~/.django_secret_key'
    )

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
