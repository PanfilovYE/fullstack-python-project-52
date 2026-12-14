from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import ProtectedError
from django.shortcuts import redirect


class CustomLoginRequiredMixin(LoginRequiredMixin):
    permission_denied_message = 'Вы не авторизованы! Пожалуйста, выполните вход.'

    def handle_no_permission(self):
        messages.error(self.request, self.permission_denied_message)
        return redirect('login')


class SelfUserPermissionMixin(CustomLoginRequiredMixin, UserPassesTestMixin):
    self_permission_denied_message = 'У вас нет прав для изменения'

    def test_func(self):
        return self.get_object() == self.request.user

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        messages.error(self.request, self.self_permission_denied_message)
        return redirect('users:index')


class AuthorPermissionMixin(CustomLoginRequiredMixin, UserPassesTestMixin):
    author_permission_denied_message = 'Задачу может удалить только ее автор'

    def test_func(self):
        return self.get_object().author == self.request.user

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        messages.error(self.request, self.author_permission_denied_message)
        return redirect('tasks:index')


class ProtectedErrorMixin:
    protected_error_message = 'Невозможно удалить объект'

    def post(self, request, *args, **kwargs):
        try:
            return super().post(request, *args, **kwargs)
        except ProtectedError:
            messages.error(request, self.protected_error_message)
            return redirect(self.success_url)
