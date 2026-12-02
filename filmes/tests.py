from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Filme, Genero

User = get_user_model()


class MovieApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.movie = Filme.objects.create(
            titulo="Filme de teste",
            sinopse="Uma sinopse.",
            ano_lancamento=2024,
            imagem="poster.jpg",
            duracao_minutos=120,
            avaliacao=8.5,
        )

    def test_movie_list_and_detail_are_public_and_read_only(self):
        response = self.client.get("/api/filmes/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["duracao_minutos"], 120)
        self.assertEqual(response.data[0]["avaliacao"], "8.5")
        self.assertEqual(
            self.client.get(f"/api/filmes/{self.movie.pk}/").status_code,
            200,
        )
        self.assertEqual(
            self.client.post("/api/filmes/", {"titulo": "Novo"}).status_code,
            405,
        )

    def test_registration_supports_both_client_routes(self):
        password = "N0va-senha-segura!2026"
        response = self.client.post(
            "/api/usuarios/cadastro/",
            {
                "username": "cinefilo_novo",
                "email": "cinefilo@example.com",
                "password": password,
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            User.objects.get(username="cinefilo_novo").check_password(password)
        )

        legacy_response = self.client.post(
            "/api/usuarios/cadastrar/",
            {
                "username": "cinefilo_legado",
                "email": "legado@example.com",
                "password": password,
            },
        )
        self.assertEqual(legacy_response.status_code, 201)

    def test_favorites_are_jwt_protected_private_and_unique(self):
        password = "N0va-senha-segura!2026"
        User.objects.create_user(username="cinefilo", password=password)
        User.objects.create_user(username="outro", password=password)

        self.assertEqual(self.client.get("/api/favoritos/").status_code, 401)

        token_response = self.client.post(
            "/api/token/",
            {"username": "cinefilo", "password": password},
            format="json",
        )
        self.assertEqual(token_response.status_code, 200)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}"
        )

        created = self.client.post("/api/favoritos/", {"filme": self.movie.pk})
        self.assertEqual(created.status_code, 201)
        duplicate = self.client.post("/api/favoritos/", {"filme": self.movie.pk})
        self.assertEqual(duplicate.status_code, 400)
        self.assertEqual(self.client.get("/api/favoritos/").data[0]["filme"], self.movie.pk)

        other_token = self.client.post(
            "/api/token/",
            {"username": "outro", "password": password},
            format="json",
        )
        self.assertEqual(other_token.status_code, 200)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {other_token.data['access']}"
        )
        self.assertEqual(self.client.get("/api/favoritos/").data, [])
        self.assertEqual(
            self.client.delete(f"/api/favoritos/{created.data['id']}/").status_code,
            404,
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}"
        )
        self.assertEqual(
            self.client.delete(f"/api/favoritos/{created.data['id']}/").status_code,
            204,
        )


class SeedCatalogTests(TestCase):
    def run_seed(self):
        call_command("seed_catalog", stdout=StringIO())

    def test_seed_creates_twelve_movies_with_genres(self):
        self.run_seed()

        self.assertEqual(Filme.objects.count(), 12)
        self.assertEqual(
            Filme.objects.filter(duracao_minutos__gt=0, avaliacao__gt=0).count(),
            12,
        )
        godfather = Filme.objects.get(titulo="O Poderoso Chefão")
        self.assertEqual(godfather.imagem, "poster_chefao.jpg")
        self.assertSetEqual(
            set(godfather.genero.values_list("nome", flat=True)),
            {"Crime", "Drama"},
        )

    def test_seed_is_idempotent(self):
        self.run_seed()
        self.run_seed()

        self.assertEqual(Filme.objects.count(), 12)

    def test_legacy_movie_is_renamed_without_changing_its_id(self):
        legacy_movie = Filme.objects.create(
            titulo="Batman Begins",
            sinopse="Registro antigo",
            ano_lancamento=2005,
            imagem="batman.jpg",
        )
        legacy_movie.genero.add(Genero.objects.create(nome="Aventura"))

        self.run_seed()

        replaced_movie = Filme.objects.get(titulo="O Poderoso Chefão")
        self.assertEqual(replaced_movie.pk, legacy_movie.pk)
        self.assertEqual(replaced_movie.imagem, "poster_chefao.jpg")
