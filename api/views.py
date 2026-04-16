from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ShortURL
from .serializers import ShortURLSerializer
from .services import create_or_get_short_code


class ShortURLCreateView(APIView):
    def post(self, request: Request) -> Response:
        serializer = ShortURLSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        original_url = serializer.validated_data["original_url"]
        short_url, created = create_or_get_short_code(original_url)
        response_serializer = ShortURLSerializer(
            short_url, context={"request": request}
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class ShortURLDetailView(APIView):
    def get(self, request: Request, code: str) -> Response:
        short_url: ShortURL = get_object_or_404(ShortURL, code=code)
        serializer = ShortURLSerializer(short_url, context={"request": request})
        return Response(serializer.data)


class ShortURLRedirectView(APIView):
    def get(self, request: Request, code: str) -> HttpResponseRedirect:
        short_url: ShortURL = get_object_or_404(ShortURL, code=code)
        return redirect(short_url.original_url)
