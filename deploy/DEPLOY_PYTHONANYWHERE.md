# Деплой на PythonAnywhere (бесплатный план)

Проект: `Django_store`, аккаунт PythonAnywhere: **RuslanKadyrov**.
Сайт будет доступен по адресу **https://ruslankadyrov.pythonanywhere.com/**.

## 0. Что должно быть сделано заранее

- Код отправлен в GitHub (`git push`), репозиторий
  `https://github.com/Ruslandkadyrov/Django_store`.
- Есть бесплатный аккаунт **Beginner** на PythonAnywhere.

## 1. Загрузка кода

Откройте **Consoles → Bash** (New console → Bash) и выполните:

```bash
cd ~
git clone https://github.com/Ruslandkadyrov/Django_store.git
cd Django_store
```

Проверка: `ls` должен показать `store/`, `deploy/`, `requirements.txt`.

## 2. Виртуальное окружение и зависимости

В той же консоли:

```bash
mkvirtualenv --python=/usr/bin/python3.13 store-venv
pip install --upgrade pip
pip install -r ~/Django_store/requirements.txt
```

Если `python3.13` не найден, посмотрите доступные версии:

```bash
ls /usr/bin/python3.*
```

и используйте, например, `/usr/bin/python3.12`. Версия должна быть 3.10–3.13.

## 3. Секретный ключ

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))" > ~/.django_secret_key
chmod 600 ~/.django_secret_key
```

Ключ читает WSGI-файл, в репозиторий он не попадает.

## 4. База данных, статика, каталог

```bash
cd ~/Django_store/store
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py loaddata catalog
```

`loaddata catalog` загружает демо-каталог: 2 категории, 5 товаров, 3 размера.
Если каталог уже заведён вручную — пропустите.

Администратор:

```bash
python manage.py createsuperuser
```

В качестве логина используется номер телефона (поле `username`).
Не используйте пароль из локальной разработки — сайт публичный.

Проверка production-настроек:

```bash
cd ~/Django_store/store
DJANGO_DEBUG=0 \
DJANGO_SECRET_KEY="$(cat ~/.django_secret_key)" \
DJANGO_ALLOWED_HOSTS='ruslankadyrov.pythonanywhere.com' \
DJANGO_CSRF_TRUSTED_ORIGINS='https://ruslankadyrov.pythonanywhere.com' \
DJANGO_SECURE_SSL_REDIRECT=0 \
python manage.py check --deploy
```

Предупреждение `W004` про `SECURE_SSL_REDIRECT` ожидаемо: HTTPS делает
PythonAnywhere, а не Django.

## 5. Веб-приложение

1. Вкладка **Web** → **Add a new web app**.
2. **Manual configuration** → **Python 3.13** (та же версия, что у venv).
3. Заполните:
   - **Source code**: `/home/RuslanKadyrov/Django_store/store`
   - **Working directory**: `/home/RuslanKadyrov/Django_store/store`
   - **Virtualenv**: `/home/RuslanKadyrov/.virtualenvs/store-venv`
4. Ссылка **WSGI configuration file** — замените всё содержимое на шаблон
   из `deploy/pythonanywhere_wsgi.py`, подставив `RuslanKadyrov` вместо
   `YOUR_USERNAME`.
5. На вкладке **Web** в разделе **Static files** добавьте:

   | URL        | Directory                                                  |
   |------------|------------------------------------------------------------|
   | `/static/` | `/home/RuslanKadyrov/Django_store/store/staticfiles`        |
   | `/media/`  | `/home/RuslanKadyrov/Django_store/store/media`              |

6. Включите тумблер **Force HTTPS**.
7. Нажмите **Reload**.

Проверьте:

- https://ruslankadyrov.pythonanywhere.com/ → редирект на `/myapp/`;
- https://ruslankadyrov.pythonanywhere.com/admin/ → админка;
- CSS и картинки загружаются (не 404).

Если после включения Force HTTPS сайт уходит в бесконечный редирект —
убедитесь, что в WSGI стоит `DJANGO_SECURE_SSL_REDIRECT = '0'`
(это уже есть в шаблоне).

## 6. Картинки товаров

`store/media` не хранится в git. На своём компьютере:

```bash
cd /home/rusaln/my_projects/Django_store/store
zip -r media.zip media
```

Загрузите `media.zip` через **Files** в
`/home/RuslanKadyrov/Django_store/store/`, затем в Bash-консоли:

```bash
cd ~/Django_store/store
unzip -o media.zip
```

Без этого шага у товаров будут битые картинки.

## 7. Обновление сайта

На компьютере:

```bash
git add .
git commit -m "Описание изменений"
git push
```

На PythonAnywhere:

```bash
cd ~/Django_store
git pull
workon store-venv
pip install -r requirements.txt
cd store
python manage.py migrate
python manage.py collectstatic --noinput
```

Затем кнопка **Reload** на вкладке **Web**.

## 8. Ограничения бесплатного плана

- Диск **512 МБ** — не загружайте большие архивы и видео.
- Раз в 3 месяца нужно нажимать **Run until 3 months** на вкладке Web,
  иначе сайт отключат.
- Своего домена нет — только `*.pythonanywhere.com`.
- CPU ограничен: подходит для демонстрации и небольшого трафика.
- База — SQLite в `store/db.sqlite3`. Резервная копия: скачать файл через
  **Files**. Для реальной нагрузки нужен PostgreSQL.
- Бесплатный аккаунт не даёт SSH-доступа к серверу, только Bash-консоль
  в браузере.

## 9. Если что-то не работает

- **502 / 500** — ссылка **Error log** на вкладке Web.
- **Статика 404** — проверьте маппинги `/static/` и `/media/`, выполните
  `collectstatic`, нажмите Reload.
- **CSRF 403** — `DJANGO_CSRF_TRUSTED_ORIGINS` в WSGI должен точно
  совпадать с адресом сайта, включая `https://`.
- **Bad Request (400)** — `DJANGO_ALLOWED_HOSTS` не содержит домен.
- **Не пускает в админку** — проверьте `migrate` и `createsuperuser`.
