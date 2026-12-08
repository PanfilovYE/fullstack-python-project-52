from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from task_manager.statuses.models import Status


class StatusCRUDTestCase(TestCase):
    fixtures = ['users.json', 'statuses.json']

    def setUp(self):
        self.user = User.objects.get(pk=1)
        self.status1 = Status.objects.get(pk=1)
        self.status2 = Status.objects.get(pk=2)

    def test_statuses_require_login(self):
        urls = [
            reverse('statuses:index'),
            reverse('statuses:create'),
            reverse('statuses:update', args=[self.status1.pk]),
            reverse('statuses:delete', args=[self.status1.pk]),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertRedirects(response, reverse('login'))

    def test_statuses_list_view(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('statuses:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.status1.name)
        self.assertContains(response, self.status2.name)

    def test_status_create(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('statuses:create'),
            data={'name': 'На тестировании'},
            follow=True,
        )
        self.assertRedirects(response, reverse('statuses:index'))
        self.assertContains(response, 'Статус успешно создан')
        self.assertTrue(Status.objects.filter(name='На тестировании').exists())

    def test_status_create_duplicate_error(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('statuses:create'),
            data={'name': self.status1.name},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'уже существует')

    def test_status_update(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('statuses:update', args=[self.status1.pk]),
            data={'name': 'Завершен'},
            follow=True,
        )
        self.assertRedirects(response, reverse('statuses:index'))
        self.assertContains(response, 'Статус успешно изменен')
        self.status1.refresh_from_db()
        self.assertEqual(self.status1.name, 'Завершен')

    def test_status_delete(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('statuses:delete', args=[self.status1.pk]),
            follow=True,
        )
        self.assertRedirects(response, reverse('statuses:index'))
        self.assertContains(response, 'Статус успешно удален')
        self.assertFalse(Status.objects.filter(pk=self.status1.pk).exists())
