from django.db import IntegrityError
from rest_framework import viewsets, generics
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Genero, Filme, Favorito
from .serializers import (CadastroUsuarioSerializer, GeneroSerializer, FilmeSerializer, FavoritoSerializer)
from django.contrib.auth import get_user_model

User = get_user_model()

# Create your views here.

class CadastroUsuarioView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = CadastroUsuarioSerializer
    permission_classes = [AllowAny]
    
class GeneroViewSet(viewsets.ModelViewSet):
    queryset = Genero.objects.all()
    serializer_class = GeneroSerializer

class FilmeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Filme.objects.all()
    serializer_class = FilmeSerializer
    permission_classes = [AllowAny]

class FavoritoViewSet(viewsets.ModelViewSet):
    serializer_class = FavoritoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Favorito.objects.filter(usuario=self.request.user).select_related("filme")

    def perform_create(self, serializer):
        try:
            serializer.save(usuario=self.request.user)
        except IntegrityError as error:
            raise ValidationError(
                {"filme": "Este filme já está nos seus favoritos."}
            ) from error
