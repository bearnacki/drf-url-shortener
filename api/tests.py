from unittest.mock import patch

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIRequestFactory, APITestCase

from .models import ShortURL
from .serializers import ShortURLSerializer
from .services import (
    AVAILABLE_CHARS,
    create_or_get_short_code,
    generate_short_code,
)


class ShortURLServiceTests(TestCase):
    def test_generate_short_code_uses_requested_length_and_allowed_characters(
        self,
    ) -> None:
        code = generate_short_code(length=6)

        self.assertEqual(len(code), 6)
        self.assertTrue(set(code).issubset(set(AVAILABLE_CHARS)))

    def test_create_or_get_short_code_returns_existing_object_for_same_url(
        self,
    ) -> None:
        existing = ShortURL.objects.create(
            original_url="https://example.com/existing",
            code="abc123",
        )

        short_url, created = create_or_get_short_code(existing.original_url)

        self.assertFalse(created)
        self.assertEqual(short_url.pk, existing.pk)
        self.assertEqual(ShortURL.objects.count(), 1)

    def test_create_or_get_short_code_retries_after_code_collision(self) -> None:
        existing_code = "FIRST1"
        available_code = "SECOND"
        example_url = "https://example.com/url"

        ShortURL.objects.create(
            original_url="https://example.com/already-present",
            code=existing_code,
        )

        with patch(
            "api.services.generate_short_code",
            side_effect=[existing_code, available_code],
        ):
            short_url, created = create_or_get_short_code(example_url)

        self.assertTrue(created)
        self.assertEqual(short_url.code, available_code)
        self.assertEqual(short_url.original_url, example_url)


class ShortURLSerializerTests(TestCase):
    def test_serializer_redirect_and_details_links(self) -> None:
        code = "TEST12"
        original_url = "https://example.com/very-very/long/url/even-longer"

        short_url = ShortURL.objects.create(
            original_url=original_url,
            code=code,
        )
        request = APIRequestFactory().get("/")

        serializer = ShortURLSerializer(short_url, context={"request": request})

        self.assertEqual(
            serializer.data["short_url"],
            f"http://testserver/short/{code}/",
        )
        self.assertEqual(
            serializer.data["details_url"],
            f"http://testserver/api/short-urls/{code}/",
        )

    def test_serializer_rejects_invalid_url(self) -> None:
        serializer = ShortURLSerializer(
            data={"original_url": "https://not-a-valid-url"}
        )

        self.assertFalse(serializer.is_valid())


class ShortURLE2ETests(APITestCase):
    def test_create_detail_and_redirect_flow(self) -> None:
        original_url = "https://example.com/very-very/long/url/even-longer"
        create_response = self.client.post(
            "/api/short-urls/",
            {"original_url": original_url},
            format="json",
        )

        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)

        payload = create_response.json()
        code = payload["code"]

        self.assertEqual(payload["original_url"], original_url)
        self.assertEqual(payload["short_url"], f"http://testserver/short/{code}/")
        self.assertEqual(
            payload["details_url"],
            f"http://testserver/api/short-urls/{code}/",
        )

        details_response = self.client.get(f"/api/short-urls/{code}/")

        self.assertEqual(details_response.status_code, status.HTTP_200_OK)
        self.assertEqual(details_response.json(), payload)

        redirect_response = self.client.get(f"/short/{code}/", follow=False)

        self.assertEqual(redirect_response.status_code, status.HTTP_302_FOUND)
        self.assertEqual(redirect_response["Location"], original_url)

    def test_second_request_for_same_url_returns_existing_code(self) -> None:
        original_url = "https://example.com/same-url"
        first_response = self.client.post(
            "/api/short-urls/",
            {"original_url": original_url},
            format="json",
        )
        second_response = self.client.post(
            "/api/short-urls/",
            {"original_url": original_url},
            format="json",
        )

        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second_response.status_code, status.HTTP_200_OK)
        self.assertEqual(first_response.json()["code"], second_response.json()["code"])
        self.assertEqual(ShortURL.objects.count(), 1)
