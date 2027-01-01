from django.contrib.auth.models import User
from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .forms import ProfileForm
from .models import Message, Profile
from .templatetags.links import external_url

PASSWORD = "a-long-test-pass-9"


class AccountTests(TestCase):
    def register(self, **overrides):
        data = {
            "first_name": "Asha",
            "email": "asha@example.com",
            "username": "Asha",
            "password1": PASSWORD,
            "password2": PASSWORD,
            **overrides,
        }
        return self.client.post(reverse("register"), data)

    def test_registration_creates_a_profile_and_logs_in(self):
        response = self.register()
        self.assertRedirects(response, reverse("edit-account"))
        self.assertEqual(Profile.objects.get().username, "asha")

    def test_username_that_differs_only_by_case_is_rejected(self):
        User.objects.create_user("asha")
        response = self.register()
        self.assertContains(response, "already exists")
        self.assertEqual(User.objects.count(), 1)

    def test_login_ignores_username_case_and_external_next(self):
        User.objects.create_user("asha", password=PASSWORD)
        response = self.client.post(
            reverse("login"),
            {"username": "ASHA", "password": PASSWORD, "next": "https://evil.example"},
        )
        self.assertRedirects(response, reverse("account"))

    def test_logout_needs_post(self):
        self.client.force_login(User.objects.create_user("asha"))
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)
        self.client.post(reverse("logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_deleting_a_profile_deletes_its_user(self):
        User.objects.create_user("asha").profile.delete()
        self.assertFalse(User.objects.exists())


class ProfileFormTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("asha", "asha@example.com", first_name="Asha")

    def submit(self, **overrides):
        data = {"name": "Asha", "email": "a@example.com", "username": "asha", **overrides}
        return ProfileForm(data, instance=self.user.profile)

    def test_taken_username_is_a_form_error(self):
        User.objects.create_user("rohan")
        self.assertIn("username", self.submit(username="Rohan").errors)

    def test_script_links_are_rejected(self):
        self.assertIn("social_website", self.submit(social_website="javascript:alert(1)").errors)

    def test_saving_updates_the_login_account(self):
        self.submit(username="asha2").save()
        self.user.refresh_from_db()
        self.assertEqual(self.user.username, "asha2")

    def test_old_unsafe_links_are_neutralised_on_display(self):
        self.assertEqual(external_url("javascript:alert(1)"), "https://javascript:alert(1)")


class OwnershipTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner").profile
        self.other = User.objects.create_user("other").profile
        self.skill = self.owner.skill_set.create(name="Django")
        self.message = Message.objects.create(
            recipient=self.owner, sender=self.other, subject="Hi", body="Private"
        )
        self.client.force_login(self.other.user)

    def test_other_users_cannot_change_a_skill(self):
        for name in ("update-skill", "delete-skill"):
            response = self.client.post(reverse(name, args=[self.skill.id]), {"name": "Hacked"})
            self.assertEqual(response.status_code, 404)
        self.skill.refresh_from_db()
        self.assertEqual(self.skill.name, "Django")

    def test_only_the_recipient_can_read_a_message(self):
        url = reverse("message", args=[self.message.id])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.owner.user)
        self.assertContains(self.client.get(url), "Private")
        self.message.refresh_from_db()
        self.assertTrue(self.message.is_read)

    def test_private_pages_need_login(self):
        self.client.logout()
        for name in ("account", "edit-account", "inbox", "create-skill"):
            self.assertRedirects(
                self.client.get(reverse(name)), f"{reverse('login')}?next={reverse(name)}"
            )


class MessageTests(TestCase):
    def setUp(self):
        self.recipient = User.objects.create_user("owner").profile
        self.url = reverse("create-message", args=[self.recipient.id])

    def test_member_cannot_send_under_another_name(self):
        sender = User.objects.create_user("sender", "s@example.com", first_name="Sender")
        self.client.force_login(sender)
        self.client.post(self.url, {"name": "Someone else", "subject": "Hi", "body": "Hello"})
        message = Message.objects.get()
        self.assertEqual((message.name, message.sender), ("Sender", sender.profile))

    def test_visitor_must_give_name_and_email(self):
        self.client.post(self.url, {"subject": "Hi", "body": "Hello"})
        self.assertFalse(Message.objects.exists())
        self.client.post(
            self.url, {"name": "V", "email": "v@example.com", "subject": "Hi", "body": "Hello"}
        )
        self.assertIsNone(Message.objects.get().sender)


class SeedTests(TestCase):
    @override_settings(DEBUG=False)
    def test_seed_refuses_to_run_in_production(self):
        with self.assertRaises(CommandError):
            call_command("seed_demo")
        self.assertFalse(User.objects.exists())
