"""
Команда для создания суперюзера по умолчанию.
Использование: python manage.py create_superuser_default
Логин: admin / Пароль: admin1234
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Создаёт суперпользователя admin/admin1234 (если ещё не существует)'

    def handle(self, *args, **options):
        username = 'admin'
        password = 'admin1234'
        email = 'admin@qaznews.kz'

        if User.objects.filter(username=username).exists():
            self.stdout.write(
                self.style.WARNING(f'Суперпользователь "{username}" уже существует.')
            )
            return

        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(
            self.style.SUCCESS(
                f'✅ Суперпользователь создан!\n'
                f'   Логин: {username}\n'
                f'   Пароль: {password}\n'
                f'   Панель администратора: /qaznews-hidden-admin/'
            )
        )
