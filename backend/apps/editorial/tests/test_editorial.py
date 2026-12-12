from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.editorial.models import EditorialCategory, EditorialPost, FrequentlyAskedQuestion

User = get_user_model()


def get_results(data):
    if isinstance(data, dict) and "results" in data:
        return data["results"]
    return data


class EditorialAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(email="admin@example.com", password="pwd")
        self.customer = User.objects.create_user(email="cust@example.com", password="pwd")

        self.category = EditorialCategory.objects.create(name="Style", slug="style")

        # Create a published post
        self.published_post = EditorialPost.objects.create(
            title="The Art of Layering",
            slug="the-art-of-layering",
            excerpt="How to layer",
            content="Content here",
            category=self.category,
            author=self.admin,
            status=EditorialPost.Status.PUBLISHED,
            published_at=timezone.now() - timedelta(days=1),
        )

        # Create a draft post
        self.draft_post = EditorialPost.objects.create(
            title="Draft Post",
            slug="draft-post",
            content="...",
            category=self.category,
            author=self.admin,
            status=EditorialPost.Status.DRAFT,
        )

        # Create a future post
        self.future_post = EditorialPost.objects.create(
            title="Future Post",
            slug="future-post",
            content="...",
            category=self.category,
            author=self.admin,
            status=EditorialPost.Status.PUBLISHED,
            published_at=timezone.now() + timedelta(days=2),
        )

        self.list_url = reverse("editorial-posts")
        self.detail_url = reverse("editorial-post-detail", kwargs={"slug": "the-art-of-layering"})

    # --- PUBLIC VIEWS ---
    def test_public_published_article_list(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        posts = get_results(response.data)
        self.assertEqual(len(posts), 1)

    def test_draft_articles_not_visible(self):
        response = self.client.get(self.list_url)
        posts = get_results(response.data)
        self.assertNotIn("Draft Post", [p["title"] for p in posts])

    def test_future_dated_articles_not_visible(self):
        response = self.client.get(self.list_url)
        posts = get_results(response.data)
        self.assertNotIn("Future Post", [p["title"] for p in posts])

    def test_article_detail_by_slug(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "The Art of Layering")

    def test_missing_article_returns_404(self):
        url = reverse("editorial-post-detail", kwargs={"slug": "does-not-exist"})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_faq_list_and_filtering(self):
        FrequentlyAskedQuestion.objects.create(question="Q1", answer="A1", group="SHIPPING", is_active=True)
        FrequentlyAskedQuestion.objects.create(question="Q2", answer="A2", group="RETURNS", is_active=True)

        faq_url = reverse("editorial-faqs")
        response = self.client.get(faq_url)
        self.assertEqual(len(get_results(response.data)), 2)

        response_filtered = self.client.get(f"{faq_url}?group=SHIPPING")
        self.assertEqual(len(get_results(response_filtered.data)), 1)

    # --- ADMIN VIEWS ---
    def test_non_admin_cannot_create_articles(self):
        self.client.force_authenticate(user=self.customer)
        create_url = reverse("admin-editorial-post-create")
        data = {"title": "New Post", "excerpt": "Summary", "content": "...", "category": self.category.id}
        response = self.client.post(create_url, data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create_articles_with_unique_slug(self):
        self.client.force_authenticate(user=self.admin)
        create_url = reverse("admin-editorial-post-create")

        data = {
            "title": "The Art of Layering",
            "excerpt": "New summary",
            "content": "New content",
            "category": self.category.id,
        }
        response = self.client.post(create_url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(EditorialPost.objects.count(), 4)
        self.assertTrue(EditorialPost.objects.filter(slug="the-art-of-layering-1").exists())