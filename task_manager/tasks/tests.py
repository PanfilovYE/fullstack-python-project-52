from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from task_manager.labels.models import Label
from task_manager.statuses.models import Status
from task_manager.tasks.models import Task


class TaskCRUDTestCase(TestCase):
    fixtures = ['users.json', 'statuses.json', 'labels.json', 'tasks.json']

    def setUp(self):
        self.user1 = User.objects.get(pk=1)
        self.user2 = User.objects.get(pk=2)
        self.status1 = Status.objects.get(pk=1)
        self.status2 = Status.objects.get(pk=2)
        self.label1 = Label.objects.get(pk=1)
        self.label2 = Label.objects.get(pk=2)
        self.task1 = Task.objects.get(pk=1)
        self.task1.labels.add(self.label1)

        self.task2 = Task.objects.create(
            name='Вторая задача',
            description='Описание второй задачи',
            status=self.status2,
            author=self.user2,
            executor=self.user1,
        )
        self.task2.labels.add(self.label2)

    def test_tasks_require_login(self):
        urls = [
            reverse('tasks:index'),
            reverse('tasks:create'),
            reverse('tasks:detail', args=[self.task1.pk]),
            reverse('tasks:update', args=[self.task1.pk]),
            reverse('tasks:delete', args=[self.task1.pk]),
        ]
        for url in urls:
            response = self.client.get(url)
            self.assertRedirects(response, reverse('login'))

    def test_tasks_list_and_detail_view(self):
        self.client.force_login(self.user1)

        response = self.client.get(reverse('tasks:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.task1.name)
        self.assertContains(response, self.task2.name)

        detail_response = self.client.get(reverse('tasks:detail', args=[self.task1.pk]))
        self.assertEqual(detail_response.status_code, 200)
        self.assertContains(detail_response, self.task1.name)
        self.assertContains(detail_response, self.task1.description)

    def test_task_filter_by_status(self):
        self.client.force_login(self.user1)
        response = self.client.get(reverse('tasks:index'), {'status': self.status1.pk})
        self.assertContains(response, self.task1.name)
        self.assertNotContains(response, self.task2.name)

    def test_task_filter_by_executor(self):
        self.client.force_login(self.user1)
        response = self.client.get(reverse('tasks:index'), {'executor': self.user1.pk})
        self.assertContains(response, self.task2.name)
        self.assertNotContains(response, self.task1.name)

    def test_task_filter_by_label(self):
        self.client.force_login(self.user1)
        response = self.client.get(reverse('tasks:index'), {'label': self.label1.pk})
        self.assertContains(response, self.task1.name)
        self.assertNotContains(response, self.task2.name)

    def test_task_filter_self_tasks(self):
        self.client.force_login(self.user1)
        response = self.client.get(reverse('tasks:index'), {'self_tasks': 'on'})
        self.assertContains(response, self.task1.name)
        self.assertNotContains(response, self.task2.name)

    def test_task_create(self):
        self.client.force_login(self.user1)
        task_data = {
            'name': 'Новая задача',
            'description': 'Детали новой задачи',
            'status': self.status1.pk,
            'executor': self.user2.pk,
        }
        response = self.client.post(
            reverse('tasks:create'),
            data=task_data,
            follow=True,
        )
        self.assertRedirects(response, reverse('tasks:index'))
        self.assertContains(response, 'Задача успешно создана')
        created_task = Task.objects.get(name='Новая задача')
        self.assertEqual(created_task.author, self.user1)
        self.assertEqual(created_task.executor, self.user2)

    def test_task_create_duplicate_error(self):
        self.client.force_login(self.user1)
        response = self.client.post(
            reverse('tasks:create'),
            data={
                'name': self.task1.name,
                'description': 'Другое описание',
                'status': self.status1.pk,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'уже существует')

    def test_task_update(self):
        self.client.force_login(self.user2)
        response = self.client.post(
            reverse('tasks:update', args=[self.task1.pk]),
            data={
                'name': 'Обновленная задача',
                'description': 'Новое описание',
                'status': self.status2.pk,
                'executor': self.user1.pk,
            },
            follow=True,
        )
        self.assertRedirects(response, reverse('tasks:index'))
        self.assertContains(response, 'Задача успешно изменена')
        self.task1.refresh_from_db()
        self.assertEqual(self.task1.name, 'Обновленная задача')
        self.assertEqual(self.task1.status, self.status2)

    def test_task_delete_by_non_author_forbidden(self):
        self.client.force_login(self.user2)
        response = self.client.post(
            reverse('tasks:delete', args=[self.task1.pk]),
            follow=True,
        )
        self.assertRedirects(response, reverse('tasks:index'))
        self.assertContains(response, 'Задачу может удалить только ее автор')
        self.assertTrue(Task.objects.filter(pk=self.task1.pk).exists())

    def test_task_delete_by_author(self):
        self.client.force_login(self.user1)
        response = self.client.post(
            reverse('tasks:delete', args=[self.task1.pk]),
            follow=True,
        )
        self.assertRedirects(response, reverse('tasks:index'))
        self.assertContains(response, 'Задача успешно удалена')
        self.assertFalse(Task.objects.filter(pk=self.task1.pk).exists())

    def test_cannot_delete_used_status_or_user(self):
        self.client.force_login(self.user1)

        status_resp = self.client.post(
            reverse('statuses:delete', args=[self.status1.pk]),
            follow=True,
        )
        self.assertRedirects(status_resp, reverse('statuses:index'))
        self.assertContains(status_resp, 'Невозможно удалить статус')
        self.assertTrue(Status.objects.filter(pk=self.status1.pk).exists())

        user_resp = self.client.post(
            reverse('users:delete', args=[self.user1.pk]),
            follow=True,
        )
        self.assertRedirects(user_resp, reverse('users:index'))
        self.assertTrue(User.objects.filter(pk=self.user1.pk).exists())
