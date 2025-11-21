from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Post


class PostModelTest(TestCase):
    """Тесты для модели Post"""
    
    def setUp(self):
        self.post = Post.objects.create(
            title='Тестовый пост',
            content='Содержимое тестового поста'
        )
    
    def test_post_creation(self):
        """Тест создания поста"""
        self.assertEqual(self.post.title, 'Тестовый пост')
        self.assertEqual(self.post.content, 'Содержимое тестового поста')
        self.assertIsNotNone(self.post.created_at)
    
    def test_post_str(self):
        """Тест строкового представления поста"""
        self.assertEqual(str(self.post), 'Тестовый пост')


class ViewTests(TestCase):
    """Тесты для представлений"""
    
    def setUp(self):
        self.client = Client()
        self.post = Post.objects.create(
            title='Тестовый пост',
            content='Содержимое тестового поста'
        )
    
    def test_home_view(self):
        """Тест главной страницы"""
        response = self.client.get(reverse('blog:home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/home.html')
    
    def test_about_view(self):
        """Тест страницы 'О нас'"""
        response = self.client.get(reverse('blog:about'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/about.html')
    
    def test_post_list_view(self):
        """Тест списка постов"""
        response = self.client.get(reverse('blog:post_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/post_list.html')
        self.assertIn(self.post, response.context['posts'])
    
    def test_post_detail_view(self):
        """Тест детальной страницы поста"""
        response = self.client.get(reverse('blog:post_detail', kwargs={'pk': self.post.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/post_detail.html')
        self.assertEqual(response.context['post'], self.post)
    
    def test_post_detail_view_404(self):
        """Тест 404 для несуществующего поста"""
        response = self.client.get(reverse('blog:post_detail', kwargs={'pk': 999}))
        self.assertEqual(response.status_code, 404)
    
    def test_post_create_view_get(self):
        """Тест GET запроса для создания поста"""
        response = self.client.get(reverse('blog:post_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/post_form.html')
    
    def test_post_create_view_post(self):
        """Тест POST запроса для создания поста"""
        data = {
            'title': 'Новый пост',
            'content': 'Содержимое нового поста'
        }
        response = self.client.post(reverse('blog:post_create'), data)
        self.assertEqual(response.status_code, 302)  # Редирект после успешного создания
        self.assertTrue(Post.objects.filter(title='Новый пост').exists())
    
    def test_post_create_view_invalid_data(self):
        """Тест создания поста с невалидными данными"""
        data = {
            'title': '',  # Пустой заголовок
            'content': 'Содержимое'
        }
        response = self.client.post(reverse('blog:post_create'), data)
        self.assertEqual(response.status_code, 200)  # Остается на странице формы
        self.assertFalse(Post.objects.filter(content='Содержимое').exists())
    
    def test_post_update_view_get(self):
        """Тест GET запроса для редактирования поста"""
        response = self.client.get(reverse('blog:post_update', kwargs={'pk': self.post.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/post_form.html')
    
    def test_post_update_view_post(self):
        """Тест POST запроса для редактирования поста"""
        data = {
            'title': 'Обновленный пост',
            'content': 'Обновленное содержимое'
        }
        response = self.client.post(reverse('blog:post_update', kwargs={'pk': self.post.pk}), data)
        self.assertEqual(response.status_code, 302)  # Редирект после успешного обновления
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Обновленный пост')
    
    def test_post_delete_view_get(self):
        """Тест GET запроса для удаления поста"""
        response = self.client.get(reverse('blog:post_delete', kwargs={'pk': self.post.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'blog/post_confirm_delete.html')
    
    def test_post_delete_view_post(self):
        """Тест POST запроса для удаления поста"""
        post_id = self.post.pk
        response = self.client.post(reverse('blog:post_delete', kwargs={'pk': post_id}))
        self.assertEqual(response.status_code, 302)  # Редирект после успешного удаления
        self.assertFalse(Post.objects.filter(pk=post_id).exists())


class URLTests(TestCase):
    """Тесты для маршрутов"""
    
    def setUp(self):
        self.client = Client()
        self.post = Post.objects.create(
            title='Тестовый пост',
            content='Содержимое'
        )
    
    def test_home_url(self):
        """Тест маршрута главной страницы"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
    
    def test_about_url(self):
        """Тест маршрута страницы 'О нас'"""
        response = self.client.get('/about/')
        self.assertEqual(response.status_code, 200)
    
    def test_post_list_url(self):
        """Тест маршрута списка постов"""
        response = self.client.get('/posts/')
        self.assertEqual(response.status_code, 200)
    
    def test_post_detail_url(self):
        """Тест маршрута детальной страницы поста"""
        response = self.client.get(f'/posts/{self.post.pk}/')
        self.assertEqual(response.status_code, 200)
    
    def test_post_create_url(self):
        """Тест маршрута создания поста"""
        response = self.client.get('/posts/create/')
        self.assertEqual(response.status_code, 200)
    
    def test_post_update_url(self):
        """Тест маршрута редактирования поста"""
        response = self.client.get(f'/posts/{self.post.pk}/edit/')
        self.assertEqual(response.status_code, 200)
    
    def test_post_delete_url(self):
        """Тест маршрута удаления поста"""
        response = self.client.get(f'/posts/{self.post.pk}/delete/')
        self.assertEqual(response.status_code, 200)