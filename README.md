# Mangeflix - Backend

API REST em Django e Django REST Framework para o catálogo de filmes da aplicação Mangeflix. O backend oferece autenticação por JWT, cadastro de usuários, consulta pública de filmes e gêneros e uma lista privada de favoritos.

## Tecnologias

- Python 3.13
- Django 5.2
- Django REST Framework
- Simple JWT
- django-cors-headers
- SQLite em desenvolvimento
- PostgreSQL em produção, via `DATABASE_URL`
- Gunicorn e Whitenoise

## Estrutura

```text
backend-somativa-apw/
├── mangeflix/              # Configuração principal do projeto
├── filmes/                 # App de filmes, gêneros e favoritos
│   ├── management/         # Comando seed_catalog
│   └── migrations/
├── manage.py
├── requirements.txt
└── db.sqlite3
```

## Pré-requisitos

- Python 3.13
- pip
- Git

## Instalação local

No Windows, em PowerShell:

```powershell
git clone <url-do-repositorio>
cd backend-somativa-apw

py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_catalog
python manage.py runserver
```

A API ficará disponível em `http://127.0.0.1:8000/`.

## Variáveis de ambiente

As configurações podem ser informadas por um arquivo `.env` na raiz do projeto ou pelas variáveis de ambiente do sistema.

| Variável | Descrição | Padrão local |
|---|---|---|
| `SECRET_KEY` | Chave criptográfica usada pelo Django | Chave aleatória em desenvolvimento |
| `DEBUG` | Habilita o modo de debug (`true` ou `false`) | `False` |
| `ALLOWED_HOSTS` | Hosts separados por vírgula | `localhost,127.0.0.1,.up.railway.app` |
| `DATABASE_URL` | URL de conexão com o banco | SQLite em `db.sqlite3` |
| `CORS_ALLOWED_ORIGINS` | Origens CORS separadas por vírgula | `http://localhost:5173,http://127.0.0.1:5173` |
| `CORS_ALLOWED_ORIGIN_REGEXES` | Expressões regex CORS adicionais | Vazio |
| `CSRF_TRUSTED_ORIGINS` | Origens confiáveis para CSRF | `https://*.up.railway.app` |

Exemplo de `.env` para desenvolvimento:

```dotenv
SECRET_KEY=troque-esta-chave
DEBUG=true
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
DATABASE_URL=sqlite:///db.sqlite3
```

## Banco de dados

Quando `DATABASE_URL` não é definida, o projeto usa SQLite em `db.sqlite3`. Para aplicar alterações no banco:

```powershell
python manage.py makemigrations
python manage.py migrate
```

O comando abaixo cria ou atualiza 12 filmes de exemplo e seus gêneros:

```powershell
python manage.py seed_catalog
```

## Endpoints

| Método | Rota | Autenticação | Descrição |
|---|---|---|---|
| `GET` | `/` | Não | Resposta básica da API |
| `GET` | `/api/generos/` | JWT | Lista gêneros |
| `GET` | `/api/generos/{id}/` | JWT | Detalha um gênero |
| `GET` | `/api/filmes/` | Não | Lista filmes |
| `GET` | `/api/filmes/{id}/` | Não | Detalha um filme |
| `GET`, `POST`, `DELETE` | `/api/favoritos/` | JWT | Lista, cria ou remove favoritos do usuário autenticado |
| `POST` | `/api/usuarios/cadastro/` | Não | Cadastra um usuário |
| `POST` | `/api/usuarios/cadastrar/` | Não | Rota de cadastro compatível com clientes antigos |
| `POST` | `/api/token/` | Não | Obtém access token e refresh token |
| `POST` | `/api/token/refresh/` | Não | Obtém um novo access token |
| `GET` | `/admin/` | Sessão Django | Administração |

### Cadastro

```http
POST /api/usuarios/cadastro/
Content-Type: application/json

{
  "username": "cinefilo",
  "email": "cinefilo@example.com",
  "password": "UmaSenhaSegura123!"
}
```

### Login JWT

```http
POST /api/token/
Content-Type: application/json

{
  "username": "cinefilo",
  "password": "UmaSenhaSegura123!"
}
```

Use o access token nas requisições protegidas:

```http
Authorization: Bearer <access_token>
```

O access token tem validade padrão de 60 minutos.

### Favoritos

```http
POST /api/favoritos/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "filme": 1
}
```

Cada usuário só pode adicionar um mesmo filme uma vez à sua lista de favoritos.

## Testes

Executar a suíte do app:

```powershell
python manage.py test filmes
```

Ou todos os testes registrados no projeto:

```powershell
python manage.py test
```

O workflow de CI em `.github/workflows/ci.yml` executa os testes com Python 3.13.

## Produção

Exemplo de comando usado por plataformas compatíveis com WSGI:

```shell
python manage.py collectstatic --noinput
gunicorn mangeflix.wsgi:application
```

Em produção, defina `SECRET_KEY`, `DEBUG=false`, `ALLOWED_HOSTS`, `DATABASE_URL`, `CORS_ALLOWED_ORIGINS` e `CSRF_TRUSTED_ORIGINS` com valores adequados ao ambiente.
