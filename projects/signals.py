from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Project, Review


@receiver([post_save, post_delete], sender=Review)
def refresh_project_votes(instance, **kwargs):
    """Keep the stored totals right, including when a reviewer's account is deleted."""
    Project.refresh_votes(instance.project_id)
