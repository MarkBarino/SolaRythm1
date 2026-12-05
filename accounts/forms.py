from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError
from .models import CustomUser


SIGNUP_PASSWORD_VALIDATORS = password_validation.get_password_validators(
    [
        validator
        for validator in settings.AUTH_PASSWORD_VALIDATORS
        if validator["NAME"] != "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    ]
)


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ("username", "email", "first_name", "last_name", "course")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].help_text = password_validation.password_validators_help_text_html(
            password_validators=SIGNUP_PASSWORD_VALIDATORS
        )

    def validate_password_for_user(self, user, password_field_name="password2"):
        password = self.cleaned_data.get(password_field_name)
        if password:
            try:
                password_validation.validate_password(
                    password, user, password_validators=SIGNUP_PASSWORD_VALIDATORS
                )
            except ValidationError as error:
                self.add_error(password_field_name, error)


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ("first_name", "last_name", "email", "course")
