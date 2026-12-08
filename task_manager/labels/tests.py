from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from task_manager.labels.models import Label
from task_manager.statuses.models import Status
from task_manager.tasks.models import Task


class LabelCRUDTestCase(TestCase):
    fixtures = ['users.json', 'statuses.json', 'labels.json', 'tasks.json']

    def setUp(self):
        self.user = User.objects.get(pk=1)
        self.status = Status.objects.get(pk=1)
        self.label1 = Label.objects.get(pk=1)
        self.label2 = Label.objects.get(pk=2)
        self.task1 = Task.objects.get(pk=1)

    def test_labels_require_login(self):
        urls = [
            reverse('labels:index'),
            reverse('labels:create'),
            reverse('labels:update', args=[self.label1.pk]),
            reverse('labels:delete', args=[self.label1.pk]),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertRedirects(response, reverse('login'))

    def test_labels_list_view(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('labels:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.label1.name)
        self.assertContains(response, self.label2.name)

    def test_label_create(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('labels:create'),
            data={'name': 'Документация'},
            follow=True,
        )
        self.assertRedirects(response, reverse('labels:index'))
        self.assertContains(response, 'Метка успешно создана')
        self.assertTrue(Label.objects.filter(name='Документация').exists())

    def test_label_create_duplicate_error(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('labels:create'),
            data={'name': self.label1.name},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'уже существует')

    def test_label_update(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('labels:update', args=[self.label1.pk]),
            data={'name': 'Критичный баг'},
            follow=True,
        )
        self.assertRedirects(response, reverse('labels:index'))
        self.assertContains(response, 'Метка успешно изменена')
        self.label1.refresh_from_db()
        self.assertEqual(self.label1.name, 'Критичный баг')

    def test_label_delete_unused(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('labels:delete', args=[self.label2.pk]),
            follow=True,
        )
        self.assertRedirects(response, reverse('labels:index'))
        self.assertContains(response, 'Метка успешно удалена')
        self.assertFalse(Label.objects.filter(pk=self.label2.pk).exists())

    def test_label_delete_used_in_task_forbidden(self):
        self.client.force_login(self.user)
        self.task1.labels.add(self.label1)

        response = self.client.post(
            reverse('labels:delete', args=[self.label1.pk]),
            follow=True,
        )
        self.assertRedirects(response, reverse('labels:index'))
        self.assertContains(response, 'Невозможно удалить метку')
        self.assertTrue(Label.objects.filter(pk=self.label1.pk).exists())

    def test_task_create_with_multiple_labels(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('tasks:create'),
            data={
                'name': 'Задача с метками',
                'description': 'Проверка меток',
                'status': self.status.pk,
                'labels': [self.label1.pk, self.label2.pk],
            },
            follow=True,
        )
        self.assertRedirects(response, reverse('tasks:index'))
        task = Task.objects.get(name='Задача с метками')
        self.assertEqual(list(task.labels.all()), [self.label1, self.label2])

        detail_resp = self.client.get(reverse('tasks:detail', args=[task.pk]))
        self.assertContains(detail_resp, self.label1.name)
        self.assertContains(detail_resp, self.label2.name)
