from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class UserCRUDTestCase(TestCase):
    fixtures = ["users.json"]

    def setUp(self):
        self.user1 = User.objects.get(pk=1)
        self.user2 = User.objects.get(pk=2)

    def test_users_list_view(self):
        response = self.client.get(reverse("users:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.user1.username)
        self.assertContains(response, self.user2.username)

    def test_user_create(self):
        response = self.client.get(reverse("users:create"))
        self.assertEqual(response.status_code, 200)

        user_data = {
            "first_name": "Петр",
            "last_name": "Сидоров",
            "username": "petr_sidorov",
            "password1": "StrongPass123!",
            "password2": "StrongPass123!",
        }
        response = self.client.post(
            reverse("users:create"), data=user_data, follow=True
        )
        self.assertRedirects(response, reverse("login"))
        self.assertContains(response, "Пользователь успешно зарегистрирован")
        self.assertTrue(User.objects.filter(username="petr_sidorov").exists())

    def test_user_update_self(self):
        self.client.force_login(self.user1)
        update_data = {
            "first_name": "ИванОбновленный",
            "last_name": "Петров",
            "username": "ivan_petrov",
            "password1": "NewPass123!",
            "password2": "NewPass123!",
        }
        response = self.client.post(
            reverse("users:update", args=[self.user1.pk]),
            data=update_data,
            follow=True,
        )
        self.assertRedirects(response, reverse("users:index"))
        self.assertContains(response, "Пользователь успешно изменен")
        self.user1.refresh_from_db()
        self.assertEqual(self.user1.first_name, "ИванОбновленный")

    def test_user_update_other_forbidden(self):
        self.client.force_login(self.user1)
        response = self.client.get(
            reverse("users:update", args=[self.user2.pk]), follow=True
        )
        self.assertRedirects(response, reverse("users:index"))
        self.assertContains(response, "У вас нет прав для изменения")

    def test_user_delete_self(self):
        self.client.force_login(self.user1)
        response = self.client.post(
            reverse("users:delete", args=[self.user1.pk]),
            follow=True,
        )
        self.assertRedirects(response, reverse("users:index"))
        self.assertContains(response, "Пользователь успешно удален")
        self.assertFalse(User.objects.filter(pk=self.user1.pk).exists())

    def test_user_delete_other_forbidden(self):
        self.client.force_login(self.user1)
        response = self.client.post(
            reverse("users:delete", args=[self.user2.pk]),
            follow=True,
        )
        self.assertRedirects(response, reverse("users:index"))
        self.assertContains(response, "У вас нет прав для изменения")
        self.assertTrue(User.objects.filter(pk=self.user2.pk).exists())

    def test_login_and_logout(self):
        user = User.objects.create_user(
            username="login_user", password="TestPassword123!"
        )
        response = self.client.post(
            reverse("login"),
            data={"username": user.username, "password": "TestPassword123!"},
            follow=True,
        )
        self.assertRedirects(response, reverse("index"))
        self.assertContains(response, "Вы залогинены")

        response = self.client.post(reverse("logout"), follow=True)
        self.assertRedirects(response, reverse("index"))
        self.assertContains(response, "Вы разлогинены")
