"""Signal receivers that keep profiles and activity in sync."""
from django.contrib.auth.signals import user_logged_in
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.translation import gettext

from .models import ActivityType, Profile, User, log_activity


@receiver(post_save, sender=User)
def ensure_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)


@receiver(user_logged_in)
def track_login(sender, request, user, **kwargs):
    if request is not None and getattr(request, "_nova_skip_login_activity", False):
        return
    profile, _ = Profile.objects.get_or_create(user=user)
    profile.register_activity()
    log_activity(
        user,
        ActivityType.LOGIN,
        gettext("Signed in to NOVA"),
        gettext("Session started successfully"),
    )
