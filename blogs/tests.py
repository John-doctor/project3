"""按课件第 4 页「Who can change a post?」的访问规则写测试。"""
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost


class BlogAccessTests(TestCase):
    def setUp(self):
        self.mina = User.objects.create_user('Mina', password='pw')
        self.kai = User.objects.create_user('Kai', password='pw')
        self.post = BlogPost.objects.create(
            title='The lakeside loop', text='Start from the library.', owner=self.mina
        )

    def test_guest_can_read_home_and_detail(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get(f'/posts/{self.post.pk}/').status_code, 200)

    def test_guest_must_login_to_write_or_edit(self):
        r1 = self.client.get('/posts/new/')
        self.assertEqual(r1.status_code, 302)
        self.assertIn('/accounts/login/', r1['Location'])
        r2 = self.client.get(f'/posts/{self.post.pk}/edit/')
        self.assertEqual(r2.status_code, 302)
        self.assertIn('/accounts/login/', r2['Location'])

    def test_logged_in_user_can_publish_and_author_can_edit(self):
        self.client.login(username='Mina', password='pw')
        r = self.client.post('/posts/new/', {'title': 'New post', 'text': 'Hello'})
        created = BlogPost.objects.get(title='New post')
        self.assertEqual(created.owner, self.mina)
        self.assertRedirects(r, f'/posts/{created.pk}/')

        r = self.client.post(
            f'/posts/{self.post.pk}/edit/',
            {'title': 'The lakeside loop at sunset', 'text': 'Changed text.'},
        )
        self.assertRedirects(r, f'/posts/{self.post.pk}/')
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'The lakeside loop at sunset')
        self.assertEqual(self.post.text, 'Changed text.')
        self.assertEqual(self.post.owner, self.mina)

    def test_other_user_cannot_edit_but_can_read(self):
        self.client.login(username='Kai', password='pw')
        self.assertEqual(self.client.get(f'/posts/{self.post.pk}/').status_code, 200)
        r = self.client.get(f'/posts/{self.post.pk}/edit/')
        self.assertEqual(r.status_code, 403)
        r = self.client.post(f'/posts/{self.post.pk}/edit/', {'title': 'Hacked', 'text': 'nope'})
        self.assertEqual(r.status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'The lakeside loop')

    def test_invalid_edit_keeps_old_row(self):
        self.client.login(username='Mina', password='pw')
        r = self.client.post(f'/posts/{self.post.pk}/edit/', {'title': '', 'text': 'x'})
        self.assertEqual(r.status_code, 200)  # 重新显示表单和错误
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'The lakeside loop')

    def test_home_orders_newest_first(self):
        newer = BlogPost.objects.create(title='Second', text='t', owner=self.mina)
        html = self.client.get(reverse('blogs:home')).content.decode()
        self.assertLess(html.index(newer.title), html.index(self.post.title))
