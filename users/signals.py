"""Keep each Django user and its public profile in step."""

from django.contrib.auth.models import User
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=User)
def create_profile(instance, created, raw=False, **kwargs):
    if created and not raw:
        Profile.objects.create(
            user=instance,
            username=instance.username,
            email=instance.email,
            name=instance.first_name or instance.username,
        )


@receiver(post_save, sender=Profile)
def sync_user_from_profile(instance, created, raw=False, **kwargs):
    if created or raw or instance.user_id is None:
        return
    user = instance.user
    user.first_name = (instance.name or "")[:150]
    user.email = instance.email or ""
    user.username = instance.username or user.username
    user.save(update_fields=["first_name", "email", "username"])


@receiver(post_delete, sender=Profile)
def delete_user_with_profile(instance, **kwargs):
    User.objects.filter(id=instance.user_id).delete()
