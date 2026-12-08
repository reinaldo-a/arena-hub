# ArenaHub

Sistema web para organizar competições esportivas. A aplicação usa Django, PostgreSQL e Bootstrap. O Pillow valida as imagens enviadas como escudos.

## Executar com Docker Compose

Pré-requisitos: Docker e Docker Compose.

```bash
cp -n .env.example .env
docker compose up --build
```

O serviço web aplica as migrações ao iniciar. Acesse [http://localhost:8000](http://localhost:8000).

Em outro terminal, crie um superusuário para administrar os cadastros e as permissões.

```bash
docker compose exec web python manage.py createsuperuser
```

## Executar localmente com SQLite

A partir da pasta que contém este README, use Python 3.12 ou superior. Se Django e Pillow já estiverem instalados, avance para os comandos de inicialização. Para preparar um ambiente virtual novo, execute:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install 'Django>=5.2,<6.2' 'Pillow>=11'
```

```bash
cd src
export DJANGO_USE_SQLITE=1 DJANGO_DEBUG=1
python3 manage.py migrate
python3 manage.py createsuperuser
python3 manage.py runserver
```

Acesse [http://127.0.0.1:8000](http://127.0.0.1:8000) com a conta criada. Os dados locais ficam em `src/db.sqlite3`. Em um terminal novo, exporte as mesmas variáveis antes de iniciar o servidor.

## Funcionalidades

| Caminho | Funcionalidade |
| --- | --- |
| `/modalidades/` | Listar, consultar, cadastrar, editar e excluir modalidades. |
| `/campeonatos/` | Listar, consultar, cadastrar, editar e excluir campeonatos. |
| `/equipes/` | Listar, consultar, cadastrar, editar e excluir equipes, com envio opcional de escudo. |
| `/jogadores/` | Listar, consultar, cadastrar, editar e excluir jogadores vinculados a equipes. |
| `/inscricoes/` | Listar, consultar, cadastrar, editar e excluir inscrições de equipes em campeonatos. |
| `/partidas/` | Listar, consultar, cadastrar, editar e excluir partidas entre equipes inscritas no campeonato. |
| `/admin/` | Administrar usuários, permissões e os demais cadastros. |

As telas de listagem e detalhe exigem login. Para criar, editar ou excluir registros, a conta precisa da permissão correspondente, que pode ser concedida no painel administrativo. Para cadastrar uma inscrição, cadastre primeiro a equipe e o campeonato. Cada equipe pode ter uma inscrição por campeonato. Para cadastrar uma partida, as duas equipes precisam estar inscritas no campeonato.

## Modelo de dados

![Diagrama de classes de referência do ArenaHub](image.png)

- Uma modalidade pode ter vários campeonatos. O projeto mantém a chave estrangeira existente em `Campeonato.modalidade`.
- Uma inscrição vincula uma equipe a um campeonato.
- Um jogador pertence a uma equipe. Uma partida pertence a um campeonato e referencia duas equipes distintas, mandante e visitante. O resultado pode ser preenchido depois da partida.
- As relações de jogador e partida seguem as chaves estrangeiras descritas nos campos do diagrama. O vínculo do jogador com campeonatos passa pela equipe.
- Equipes vinculadas a inscrições, jogadores ou partidas têm exclusão protegida. Ao excluir um campeonato, suas partidas e inscrições são removidas.

Os escudos enviados no ambiente local ficam em `src/media/escudos/` e são servidos pelo Django com `DJANGO_DEBUG=1`.
