from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Project, Review, Tag


class ProjectTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner").profile
        self.other = User.objects.create_user("other").profile
        self.project = Project.objects.create(owner=self.owner, title="Original")
        self.url = reverse("project", args=[self.project.id])

    def votes(self):
        self.project.refresh_from_db()
        return self.project.vote_total, self.project.vote_ratio

    def test_other_users_cannot_edit_or_delete(self):
        self.client.force_login(self.other.user)
        for name in ("update-project", "delete-project"):
            response = self.client.post(reverse(name, args=[self.project.id]), {"title": "Hacked"})
            self.assertEqual(response.status_code, 404)
        self.project.refresh_from_db()
        self.assertEqual(self.project.title, "Original")

    def test_editing_replaces_tags_and_reuses_existing_ones(self):
        self.project.tags.add(Tag.objects.create(name="Old"))
        Tag.objects.create(name="Django")
        self.client.force_login(self.owner.user)
        self.client.post(
            reverse("update-project", args=[self.project.id]),
            {"title": "New", "tag_names": "django, Machine Learning, DJANGO,"},
        )
        names = set(self.project.tags.values_list("name", flat=True))
        self.assertEqual(names, {"Django", "Machine Learning"})

    def test_owner_cannot_review_own_project(self):
        self.client.force_login(self.owner.user)
        self.client.post(self.url, {"value": "up"})
        self.assertFalse(Review.objects.exists())

    def test_one_review_per_member_and_totals_follow(self):
        self.client.force_login(self.other.user)
        self.client.post(self.url, {"value": "up"})
        self.client.post(self.url, {"value": "down"})
        self.assertEqual(self.votes(), (1, 100))

    def test_totals_drop_when_a_reviewer_is_deleted(self):
        Review.objects.create(project=self.project, owner=self.other, value="up")
        self.other.user.delete()
        self.assertEqual(self.votes(), (0, 0))

    def test_anonymous_review_goes_to_login(self):
        response = self.client.post(self.url, {"value": "up"})
        self.assertRedirects(response, f"{reverse('login')}?next={self.url}")
        self.assertFalse(Review.objects.exists())

    def test_invalid_vote_shows_an_error(self):
        self.client.force_login(self.other.user)
        response = self.client.post(self.url, {"value": "sideways"})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Review.objects.exists())

    def test_search_keeps_query_in_page_links_and_survives_bad_pages(self):
        for number in range(8):
            Project.objects.create(owner=self.owner, title=f"Match {number}")
        response = self.client.get(reverse("projects"), {"search_query": "match", "page": "oops"})
        self.assertContains(response, "search_query=match&amp;page=2")
        self.assertNotContains(response, "Original")

    def test_unknown_project_is_404(self):
        url = reverse("project", args=["00000000-0000-0000-0000-000000000000"])
        self.assertEqual(self.client.get(url).status_code, 404)
