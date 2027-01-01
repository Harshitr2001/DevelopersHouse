import uuid

from django.db import models
from django.db.models import Count, Q

from developersHouse.validators import validate_image_size, validate_web_link
from users.models import Profile


class ProjectQuerySet(models.QuerySet):
    def for_listing(self):
        return self.select_related("owner").prefetch_related("tags")

    def search(self, query):
        if not query:
            return self
        return self.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(owner__name__icontains=query)
            | Q(tags__name__icontains=query)
        ).distinct()


class Project(models.Model):
    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True, editable=False)
    owner = models.ForeignKey(Profile, null=True, blank=True, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    featured_image = models.ImageField(null=True, blank=True, validators=[validate_image_size])
    demo_link = models.CharField(
        max_length=2000, null=True, blank=True, validators=[validate_web_link]
    )
    source_link = models.CharField(
        max_length=2000, null=True, blank=True, validators=[validate_web_link]
    )
    tags = models.ManyToManyField("Tag", blank=True)
    vote_total = models.IntegerField(default=0, null=True, blank=True)
    vote_ratio = models.IntegerField(default=0, null=True, blank=True)
    created = models.DateTimeField(auto_now_add=True)

    objects = ProjectQuerySet.as_manager()

    class Meta:
        ordering = ["-vote_ratio", "-vote_total", "title"]

    def __str__(self):
        return self.title

    @classmethod
    def refresh_votes(cls, project_id):
        votes = Review.objects.filter(project_id=project_id).aggregate(
            total=Count("id"), up=Count("id", filter=Q(value=Review.Vote.UP))
        )
        ratio = round(votes["up"] * 100 / votes["total"]) if votes["total"] else 0
        cls.objects.filter(id=project_id).update(vote_total=votes["total"], vote_ratio=ratio)

    def review_blocked_reason(self, profile):
        """Say why this profile cannot review the project, or return None when it can."""
        if profile == self.owner:
            return "You cannot review your own project."
        if self.review_set.filter(owner=profile).exists():
            return "You have already reviewed this project."
        return None


class Review(models.Model):
    class Vote(models.TextChoices):
        UP = "up", "Up Vote"
        DOWN = "down", "Down Vote"

    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True, editable=False)
    owner = models.ForeignKey(Profile, on_delete=models.CASCADE, null=True)
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    body = models.TextField(null=True, blank=True)
    value = models.CharField(max_length=200, choices=Vote.choices)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["owner", "project"]]

    def __str__(self):
        return self.value


class Tag(models.Model):
    id = models.UUIDField(default=uuid.uuid4, unique=True, primary_key=True, editable=False)
    name = models.CharField(max_length=200)
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
