# Деплой на PythonAnywhere (бесплатный план)

Инструкция для проекта `Django_store`. Замените `YOUR_USERNAME` на ваш логин
PythonAnywhere, а `YOUR_SECRET_KEY` — на случайную строку.

## 1. Регистрация

1. Откройте https://www.pythonanywhere.com/registration/register/beginner/
2. Создайте бесплатный аккаунт **Beginner**.
3. Запомните логин: сайт будет доступен по адресу
   `https://YOUR_USERNAME.pythonanywhere.com`.

## 2. Загрузка кода

В панели PythonAnywhere откройте **Consoles → Bash** и выполните:

```bash
cd ~
git clone https://github.com/Ruslandkadyrov/Django_store.git
cd Django_store
```

Если репозиторий приватный, вместо этого загрузите архив проекта через
**Files** и распакуйте его в `~/Django_store`.

## 3. Виртуальное окружение и зависимости

В том же Bash-консоле:

```bash
mkvirtualenv --python=/usr/bin/python3.13 store-venv
pip install --upgrade pip
pip install -r ~/Django_store/requirements.txt
```

Если `python3.13` недоступен, посмотрите список версий:

```bash
ls /usr/bin/python3.*
```

и укажите, например, `/usr/bin/python3.12`.

## 4. База данных, статика и админ

```bash
cd ~/Django_store/store
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

`createsuperuser` спросит номер телефона (он же логин), имя и пароль.
Пароль должен проходить валидаторы Django: не короче 8 символов и не слишком
простой.

### Демо-товары (необязательно)

В репозитории есть фикстура с текущим каталогом. На пустой базе можно
загрузить её:

```bash
cd ~/Django_store/store
python manage.py loaddata catalog
```

Картинки товаров нужно отдельно загрузить в `media` (см. шаг 6).

## 5. Настройка веб-приложения

1. Откройте вкладку **Web**.
2. **Add a new web app** → **Manual configuration** → **Python 3.13**.
3. Заполните:
   - **Source code**: `/home/YOUR_USERNAME/Django_store/store`
   - **Working directory**: `/home/YOUR_USERNAME/Django_store/store`
   - **Virtualenv**: `/home/YOUR_USERNAME/.virtualenvs/store-venv`
4. Нажмите на ссылку **WSGI configuration file** и замените содержимое на
   шаблон из `deploy/pythonanywhere_wsgi.py` (файл есть в репозитории).
   Обязательно поменяйте `YOUR_USERNAME` и `YOUR_SECRET_KEY`.

Секрет можно сгенерировать так (в Bash-консоле):

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

5. На той же вкладке **Web** добавьте статические файлы:

   | URL       | Directory                                             |
   |-----------|-------------------------------------------------------|
   | `/static/` | `/home/YOUR_USERNAME/Django_store/store/staticfiles` |
   | `/media/`  | `/home/YOUR_USERNAME/Django_store/store/media`       |

6. Нажмите зелёную кнопку **Reload**.

Сайт: `https://YOUR_USERNAME.pythonanywhere.com/` — корень перенаправит на
`/myapp/`. Админка: `https://YOUR_USERNAME.pythonanywhere.com/admin/`.

## 6. Загрузка картинок товаров

Картинки лежат в `store/media` и не хранятся в git. На своём компьютере
создайте архив:

```bash
cd /home/rusaln/my_projects/Django_store/store
zip -r media.zip media
```

Загрузите `media.zip` через **Files** в
`/home/YOUR_USERNAME/Django_store/store/`, затем в Bash-консоле:

```bash
cd ~/Django_store/store
unzip -o media.zip
```

После распаковки проверьте, что файл, например, `media/products/...` виден в
админке.

## 7. Обновление сайта после изменений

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

## 8. Полезное и ограничения бесплатного плана

- **Диск 512 МБ**, поэтому не загружайте большие архивы и видео.
- Раз в 3 месяца PythonAnywhere просит нажать кнопку продления
  («Run until 3 months»), иначе сайт отключат.
- Своего домена на free-плане нет — только `*.pythonanywhere.com`.
- CPU ограничен, поэтому сайт подходит для демонстрации и небольшого
  количества посетителей.
- База — SQLite. Для магазина с реальной нагрузкой лучше PostgreSQL.
- Резервная копия БД: скачайте `store/db.sqlite3` через **Files**.
- Не публикуйте `DJANGO_SECRET_KEY` и не включайте `DJANGO_DEBUG=1` на
  публичном сайте.

## 9. Если что-то не работает

- **502 / 500**: откройте ссылку **Error log** на вкладке **Web**.
- **Статика не грузится**: проверьте маппинги `/static/` и `/media/`, а также
  что `collectstatic` выполнен.
- **CSRF 403**: проверьте `DJANGO_CSRF_TRUSTED_ORIGINS` в WSGI-файле —
  он должен совпадать с адресом сайта.
- **Не пускает в админку**: проверьте, что `migrate` выполнен и
  `createsuperuser` создал пользователя.
- Проверка настроек:

  ```bash
  cd ~/Django_store/store
  DJANGO_DEBUG=0 \
  DJANGO_SECRET_KEY='ваш-секрет' \
  DJANGO_ALLOWED_HOSTS='YOUR_USERNAME.pythonanywhere.com' \
  python manage.py check --deploy
  ```
