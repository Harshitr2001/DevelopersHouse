from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Message, Profile, Skill


class LoginForm(AuthenticationForm):
    def clean_username(self):
        """Usernames are stored in lower case; older accounts may still have capitals."""
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            return username
        return username.lower()


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ["first_name", "email", "username"]
        labels = {"first_name": "Name"}
        help_texts = {"username": "Letters, digits and @ . + - _ only."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = True
        self.fields["email"].required = True

    def clean_username(self):
        # Django returns None here when the name is taken.
        username = super().clean_username()
        return username.lower() if username else username


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            "name",
            "email",
            "username",
            "location",
            "short_intro",
            "bio",
            "profile_image",
            "social_github",
            "social_linkedin",
            "social_twitter",
            "social_youtube",
            "social_website",
        ]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 6}),
            **{
                f"social_{site}": forms.URLInput(attrs={"placeholder": "https://"})
                for site in ("github", "linkedin", "twitter", "youtube", "website")
            },
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("name", "email", "username"):
            self.fields[name].required = True

    def clean_username(self):
        """The profile username is also the login name, so the account rules apply."""
        username = self.cleaned_data["username"].lower()
        User._meta.get_field("username").run_validators(username)
        if (
            User.objects.filter(username__iexact=username)
            .exclude(id=self.instance.user_id)
            .exists()
        ):
            raise forms.ValidationError("A user with that username already exists.")
        return username


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ["name", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}
        help_texts = {"description": "Optional. Skills without one are listed as other skills."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["name"].required = True


class MessageForm(forms.ModelForm):
    """Visitors must give a name and email. Members are identified by their account."""

    class Meta:
        model = Message
        fields = ["name", "email", "subject", "body"]
        labels = {"body": "Message"}
        widgets = {"body": forms.Textarea(attrs={"rows": 6})}

    def __init__(self, *args, sender=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.sender = sender
        if sender:
            del self.fields["name"], self.fields["email"]
        for field in self.fields.values():
            field.required = True

    def send_to(self, recipient):
        message = self.save(commit=False)
        message.recipient = recipient
        if self.sender:
            message.sender = self.sender
            message.name = self.sender.name
            message.email = self.sender.email
        message.save()
        return message
