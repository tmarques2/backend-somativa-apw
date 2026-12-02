from rest_framework import serializers
from .models import Genero, Filme, Favorito
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()

class CadastroUsuarioSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Este nome de usuário já está em uso.")
        return value

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
        )

class GeneroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genero
        fields = "__all__"

class FilmeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Filme
        fields = "__all__"

class FavoritoSerializer(serializers.ModelSerializer):
    usuario = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Favorito
        fields = ("id", "filme", "usuario", "data_favoritado")
        read_only_fields = ("id", "usuario", "data_favoritado")

    def validate_filme(self, filme):
        if Favorito.objects.filter(
            usuario=self.context["request"].user,
            filme=filme,
        ).exists():
            raise serializers.ValidationError("Este filme já está nos seus favoritos.")
        return filme