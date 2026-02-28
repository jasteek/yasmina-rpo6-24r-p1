from django.test import TestCase, Client
from django.urls import reverse
from .models import Category, Post, Advertisement, Comment


class ModelTests(TestCase):
    """Тесты моделей"""

    def setUp(self):
        self.category = Category.objects.create(name='Спорт', slug='sport')
        self.post = Post.objects.create(
            title='Тестовая новость о спорте',
            content='Содержимое тестовой новости для проверки работы системы.',
            category=self.category
        )

    def test_category_str(self):
        self.assertEqual(str(self.category), 'Спорт')

    def test_post_str(self):
        self.assertEqual(str(self.post), 'Тестовая новость о спорте')

    def test_post_default_views(self):
        self.assertEqual(self.post.views, 0)

    def test_advertisement_str(self):
        ad = Advertisement.objects.create(
            title='Тестовая реклама', link='https://example.com', is_active=True
        )
        self.assertEqual(str(ad), 'Тестовая реклама')

    def test_comment_str(self):
        comment = Comment.objects.create(
            post=self.post, author_name='Тестер', text='Тестовый комментарий'
        )
        self.assertIn('Тестер', str(comment))


class ViewTests(TestCase):
    """Тесты страниц"""

    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Политика', slug='politics')
        self.post = Post.objects.create(
            title='Важная политическая новость',
            content='Подробности важной политической новости для тестирования поиска.',
            category=self.category
        )

    def test_index_page(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_all_news_page(self):
        response = self.client.get(reverse('all-news'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'all-news.html')

    def test_read_news_page(self):
        response = self.client.get(reverse('read-news', args=[self.post.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'read-news.html')
        self.assertContains(response, self.post.title)

    def test_views_counter_increments(self):
        self.assertEqual(self.post.views, 0)
        self.client.get(reverse('read-news', args=[self.post.pk]))
        self.post.refresh_from_db()
        self.assertEqual(self.post.views, 1)

    def test_views_counter_increments_twice(self):
        self.client.get(reverse('read-news', args=[self.post.pk]))
        self.client.get(reverse('read-news', args=[self.post.pk]))
        self.post.refresh_from_db()
        self.assertEqual(self.post.views, 2)

    def test_category_page(self):
        response = self.client.get(reverse('news-by-category', args=['politics']))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'news-by-category.html')
        self.assertContains(response, 'Политика')

    def test_category_page_404(self):
        response = self.client.get(reverse('news-by-category', args=['nonexistent']))
        self.assertEqual(response.status_code, 404)

    def test_search_page(self):
        response = self.client.get(reverse('search'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'search.html')

    def test_search_with_results(self):
        response = self.client.get(reverse('search'), {'q': 'политическая'})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'search-results.html')
        self.assertContains(response, self.post.title)

    def test_search_no_results(self):
        response = self.client.get(reverse('search'), {'q': 'несуществующеезначение123'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ничего не найдено')

    def test_search_empty_query(self):
        response = self.client.get(reverse('search'), {'q': ''})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'search.html')

    def test_read_news_404(self):
        response = self.client.get(reverse('read-news', args=[99999]))
        self.assertEqual(response.status_code, 404)


class CommentTests(TestCase):
    """Тесты комментариев"""

    def setUp(self):
        self.client = Client()
        self.category = Category.objects.create(name='Бизнес', slug='business')
        self.post = Post.objects.create(
            title='Бизнес-новость', content='Текст', category=self.category
        )

    def test_post_comment(self):
        response = self.client.post(reverse('read-news', args=[self.post.pk]), {
            'author_name': 'Тестовый Пользователь',
            'text': 'Отличная статья!'
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.post.comments.count(), 1)

    def test_comment_appears_on_page(self):
        Comment.objects.create(
            post=self.post, author_name='Автор', text='Видимый комментарий', is_approved=True
        )
        response = self.client.get(reverse('read-news', args=[self.post.pk]))
        self.assertContains(response, 'Видимый комментарий')

    def test_unapproved_comment_hidden(self):
        Comment.objects.create(
            post=self.post, author_name='Автор', text='Скрытый текст12345', is_approved=False
        )
        response = self.client.get(reverse('read-news', args=[self.post.pk]))
        self.assertNotContains(response, 'Скрытый текст12345')

    def test_delete_own_comment(self):
        from django.contrib.auth.models import User
        user = User.objects.create_user('commenter', password='pass123')
        self.client.force_login(user)
        comment = Comment.objects.create(
            post=self.post, user=user, author_name='commenter', text='Мой комментарий'
        )
        response = self.client.post(reverse('delete-comment', args=[comment.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.post.comments.count(), 0)

    def test_cannot_delete_others_comment(self):
        from django.contrib.auth.models import User
        owner = User.objects.create_user('owner', password='pass123')
        other = User.objects.create_user('other', password='pass456')
        comment = Comment.objects.create(
            post=self.post, user=owner, author_name='owner', text='Чужой коммент'
        )
        self.client.force_login(other)
        self.client.post(reverse('delete-comment', args=[comment.pk]))
        self.assertEqual(self.post.comments.count(), 1)

    def test_anon_cannot_delete_comment(self):
        comment = Comment.objects.create(
            post=self.post, author_name='Аноним', text='Тест'
        )
        response = self.client.post(reverse('delete-comment', args=[comment.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn('login', response.url)
        self.assertEqual(self.post.comments.count(), 1)


class ContextProcessorTests(TestCase):
    """Тесты контекст-процессоров"""

    def setUp(self):
        self.client = Client()
        Category.objects.create(name='Технологии', slug='tech')
        Advertisement.objects.create(title='Тестовая реклама', link='https://example.com', is_active=True)

    def test_categories_in_context(self):
        response = self.client.get(reverse('index'))
        self.assertIn('nav_categories', response.context)
        self.assertEqual(response.context['nav_categories'].count(), 1)

    def test_ads_in_context(self):
        response = self.client.get(reverse('index'))
        self.assertIn('random_ads', response.context)


class RegisterTests(TestCase):
    """Тесты регистрации"""

    def setUp(self):
        self.client = Client()

    def test_register_page_loads(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/register.html')

    def test_register_success(self):
        response = self.client.post(reverse('register'), {
            'username': 'testuser',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertEqual(response.status_code, 302)

    def test_register_password_mismatch(self):
        response = self.client.post(reverse('register'), {
            'username': 'testuser',
            'password1': 'StrongPass123!',
            'password2': 'WrongPass456!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
