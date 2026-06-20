# ProjetoDock

Aplicação simples de cadastro de usuários, containerizada com Docker Compose. Um proxy Nginx serve o front-end estático e encaminha requisições de API para um backend em Flask, que persiste os dados em um banco MySQL.

## Arquitetura

```
[ Usuário / Navegador ]
          |
          v  HTTP (porta 80)
+----------------------------------------+
|         Docker Compose (rede)          |
|                                        |
|              NGINX (proxy)            |
|         /            \api/*           |
|   front-end          backend (Flask)  |
|   (estático)               |          |
|                             v          |
|                        MySQL (3306)   |
+----------------------------------------+
```

| Serviço    | Imagem / Build      | Porta exposta | Função                                  |
|------------|---------------------|----------------|------------------------------------------|
| `nginx`    | `nginx:alpine`       | `80:80`        | Serve o front-end e faz proxy para `/api/` |
| `backend`  | build (`./backend`)  | interna (5000) | API REST em Flask para gerenciar usuários |
| `db`       | `mysql:8.0`           | interna (3306) | Banco de dados, com volume persistente    |

## Estrutura do projeto

```
ProjetoDock/
├── backend/
│   ├── app.py          # API Flask (rotas /users)
│   └── Dockerfile       # Imagem do backend
├── frontend/
│   └── index.html       # Página de cadastro/listagem de usuários
├── nginx/
│   └── nginx.conf       # Configuração do proxy reverso
└── docker-compose.yml   # Orquestração dos serviços
```

## Pré-requisitos

- [Docker](https://www.docker.com/) e [Docker Compose](https://docs.docker.com/compose/) instalados.

## Como executar

> ⚠️ **Atenção**: o `docker-compose.yml` atual referencia os volumes do Nginx com caminhos absolutos do Windows (`C:\Users\laboratorio\Music\ProjetoDock\...`). Isso só funciona na máquina onde o projeto foi originalmente criado. Para rodar em outro ambiente, troque essas linhas por caminhos relativos:
>
> ```yaml
> volumes:
>   - ./frontend:/usr/share/nginx/html:ro
>   - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
> ```

1. Clone ou extraia o projeto e entre na pasta raiz:
   ```bash
   cd ProjetoDock
   ```

2. Suba os containers:
   ```bash
   docker compose up --build
   ```

3. Acesse a aplicação no navegador:
   ```
   http://localhost
   ```

4. Para parar os containers:
   ```bash
   docker compose down
   ```

   Para remover também o volume do banco de dados:
   ```bash
   docker compose down -v
   ```

## Endpoints da API

A API fica acessível através do proxy Nginx, no prefixo `/api/`.

| Método | Rota          | Descrição                  |
|--------|---------------|------------------------------|
| `GET`  | `/api/users`  | Lista todos os usuários     |
| `POST` | `/api/users`  | Cria um novo usuário (`name`, `email`) |

Exemplo de requisição via `curl`:

```bash
curl -X POST http://localhost/api/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Maria", "email": "maria@email.com"}'
```

## Variáveis de ambiente

Definidas diretamente no `docker-compose.yml`:

| Variável             | Serviço   | Valor padrão     |
|----------------------|-----------|-------------------|
| `MYSQL_ROOT_PASSWORD` | `db`      | `rootpassword`     |
| `MYSQL_DATABASE`      | `db`      | `db_users`         |
| `MYSQL_USER`          | `db`      | `user_tads`        |
| `MYSQL_PASSWORD`      | `db`      | `userpassword`     |
| `DB_HOST`             | `backend` | `db`                |

> ⚠️ Essas credenciais estão em texto plano no `docker-compose.yml` e são adequadas apenas para desenvolvimento local. Não utilize esses valores em produção — use variáveis de ambiente externas ou um arquivo `.env` (não versionado).

## Observações técnicas

- O backend aguarda alguns segundos na inicialização (`time.sleep`) e tenta se reconectar ao MySQL várias vezes, já que o container do banco pode demorar para ficar pronto.
- A tabela `users` é criada automaticamente na primeira execução, caso ainda não exista.
- Os dados do MySQL são persistidos no volume nomeado `mysql_data`, definido no `docker-compose.yml`.
