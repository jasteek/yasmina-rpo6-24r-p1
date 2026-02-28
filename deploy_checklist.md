# Инструкция по деплою QazNews на PythonAnywhere

## 1. GitHub

```bash
cd c:\Users\AZIM\Documents\новости
git init
git add .
git commit -m "QazNews initial release"
git remote add origin https://github.com/nickname/name-group-p1.git
git push -u origin main
```

## 2. PythonAnywhere — настройка

1. Зайти на [pythonanywhere.com](https://www.pythonanywhere.com/) → Consoles → Bash:
```bash
git clone https://github.com/nickname/name-group-p1.git
cd name-group-p1
mkvirtualenv qaznews --python=python3.12
pip install -r requirements.txt
```

2. Создать `.env` файл:
```bash
cat > .env << EOF
SECRET_KEY=ваш-секретный-ключ-здесь
DEBUG=False
ALLOWED_HOSTS=namegroupp1.pythonanywhere.com
EOF
```

3. Инициализировать БД и данные:
```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
python manage.py generate_data
```

## 3. PythonAnywhere — Web App

1. Web → Add new web app → Manual → Python 3.12
2. Virtualenv: `/home/namegroupp1/.virtualenvs/qaznews`
3. WSGI файл — заменить содержимое на:
```python
import os
import sys

path = '/home/namegroupp1/name-group-p1'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

4. Static files:
| URL | Directory |
|-----|-----------|
| `/static/` | `/home/namegroupp1/name-group-p1/staticfiles/` |
| `/media/` | `/home/namegroupp1/name-group-p1/media/` |

5. Нажать **Reload** → проверить сайт

## 4. Чеклист перед сдачей

- [ ] Все страницы открываются без ошибок
- [ ] Админ-панель доступна по `/admin/`
- [ ] Поиск работает
- [ ] Комментарии отправляются
- [ ] Мобильная версия адаптирована
- [ ] Регистрация и вход работают
