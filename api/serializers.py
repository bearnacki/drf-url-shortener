from django.urls import reverse
from rest_framework import serializers

from .models import ShortURL


class ShortURLSerializer(serializers.ModelSerializer):
    short_url = serializers.SerializerMethodField()
    details_url = serializers.SerializerMethodField()

    class Meta:
        model = ShortURL
        fields = ["original_url", "code", "short_url", "details_url"]
        read_only_fields = ["code", "short_url", "details_url"]

    def _build_url(self, route_name: str, code: str) -> str:
        path = reverse(route_name, kwargs={"code": code})
        request = self.context.get("request")

        if request is not None:
            return request.build_absolute_uri(path)

        return path

    def get_short_url(self, obj: ShortURL) -> str:
        return self._build_url("short-url-redirect", obj.code)

    def get_details_url(self, obj: ShortURL) -> str:
        return self._build_url("short-url-detail", obj.code)
