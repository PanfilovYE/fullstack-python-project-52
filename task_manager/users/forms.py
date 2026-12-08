from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class CustomUserCreationForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=150,
        required=True,
        label='Имя',
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        label='Фамилия',
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'username')
        labels = {
            'username': 'Имя пользователя',
        }


class CustomUserChangeForm(CustomUserCreationForm):
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if (
            User.objects.filter(username=username)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise forms.ValidationError(
                'Пользователь с таким именем уже существует.'
            )
        return username
