import uuid

from django.contrib.auth.models import User
from django.db import models
from django.db.models import Q

from developersHouse.validators import validate_image_size, validate_web_link


class ProfileQuerySet(models.QuerySet):
    def search(self, query):
        if not query:
            return self
        return self.filter(
            Q(name__icontains=query)
            | Q(short_intro__icontains=query)
            | Q(skill__name__icontains=query)
        ).distinct()


class Profile(models.Model):
    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200, blank=True, null=True)
    email = models.EmailField(max_length=500, blank=True, null=True)
    username = models.CharField(max_length=200, blank=True, null=True)
    location = models.CharField(max_length=200, blank=True, null=True)
    short_intro = models.CharField(max_length=200, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    profile_image = models.ImageField(
        null=True, blank=True, upload_to="profiles/", validators=[validate_image_size]
    )
    social_github = models.CharField(
        "GitHub", max_length=200, blank=True, null=True, validators=[validate_web_link]
    )
    social_twitter = models.CharField(
        "Twitter", max_length=200, blank=True, null=True, validators=[validate_web_link]
    )
    social_linkedin = models.CharField(
        "LinkedIn", max_length=200, blank=True, null=True, validators=[validate_web_link]
    )
    social_youtube = models.CharField(
        "YouTube", max_length=200, blank=True, null=True, validators=[validate_web_link]
    )
    social_website = models.CharField(
        "Website", max_length=200, blank=True, null=True, validators=[validate_web_link]
    )
    created = models.DateTimeField(auto_now_add=True)

    objects = ProfileQuerySet.as_manager()

    class Meta:
        ordering = ["created"]

    def __str__(self):
        return self.username or self.name or str(self.id)

    @property
    def social_links(self):
        """The filled-in links as (label, url) pairs."""
        fields = [
            self._meta.get_field(f"social_{site}")
            for site in ("github", "linkedin", "twitter", "youtube", "website")
        ]
        return [(field.verbose_name, url) for field in fields if (url := getattr(self, field.name))]


class Skill(models.Model):
    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True, editable=False)
    owner = models.ForeignKey(Profile, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200, blank=True, null=True)
    description = models.TextField(null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name or "Unnamed skill"


class Message(models.Model):
    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True, editable=False)
    sender = models.ForeignKey(Profile, on_delete=models.SET_NULL, null=True, blank=True)
    recipient = models.ForeignKey(
        Profile, on_delete=models.SET_NULL, null=True, blank=True, related_name="messages"
    )
    name = models.CharField(max_length=200, null=True, blank=True)
    email = models.EmailField(max_length=200, null=True, blank=True)
    subject = models.CharField(max_length=200, null=True, blank=True)
    body = models.TextField()
    is_read = models.BooleanField(default=False, null=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["is_read", "-created"]

    def __str__(self):
        return self.subject or "No subject"
