# ArenaHub

Sistema web para organizar competições esportivas. A aplicação usa Django, PostgreSQL e Bootstrap. O Pillow valida as imagens enviadas como escudos.

## Executar com Docker Compose

Pré-requisitos: Docker e Docker Compose.

```bash
cp -n .env.example .env
docker compose up --build
```

O serviço web aplica as migrações ao iniciar. Acesse [http://localhost:8000](http://localhost:8000).

Em outro terminal, crie as contas de teste:

```bash
docker compose exec web python manage.py criar_usuarios_teste
```

## Executar localmente com SQLite

A partir da pasta que contém este README, use Python 3.12 ou superior. Crie o ambiente virtual e instale as dependências:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

No Windows, ative o ambiente com `.venv\Scripts\activate`.

```bash
cd src
export DJANGO_USE_SQLITE=1 DJANGO_DEBUG=1
python manage.py migrate
python manage.py criar_usuarios_teste
python manage.py runserver
```

Acesse [http://127.0.0.1:8000](http://127.0.0.1:8000) com uma das contas de teste. Os dados locais ficam em `src/db.sqlite3`. Em um terminal novo, exporte as mesmas variáveis antes de iniciar o servidor.

## Credenciais de teste

O comando `criar_usuarios_teste` cria as contas abaixo. Elas servem apenas para avaliação local.

| Usuário | Senha | Acesso |
| --- | --- | --- |
| `admin` | `admin123` | Superusuário: cadastra, edita e exclui em todos os módulos e acessa `/admin/`. |
| `visitante` | `visitante123` | Conta comum: consulta listas e detalhes, mas recebe acesso negado ao tentar alterar cadastros. |

Novas contas também podem ser criadas em `/contas/cadastro/`.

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

Todas as views são funções (FBV). As telas de listagem e detalhe exigem login. Para criar, editar ou excluir registros, a conta precisa da permissão correspondente, que pode ser concedida no painel administrativo. Para cadastrar uma inscrição, cadastre primeiro a equipe e o campeonato. Cada equipe pode ter uma inscrição por campeonato. Para cadastrar uma partida, as duas equipes precisam estar inscritas no campeonato.

## Modelo de dados

![Diagrama de classes do ArenaHub](docs/diagrama-de-classes.png)

Cada seta sai da classe que guarda a chave estrangeira. Vermelho indica `CASCADE`, preto indica `PROTECT` e azul tracejado indica `SET_NULL`. O diagrama também está em [PDF](docs/diagrama-de-classes.pdf), com a legenda e as regras de validação de cada classe.

- Uma modalidade pode ter vários campeonatos (1:N). Cada campeonato tem um formato: em grupo ou individual.
- Um jogador pertence a uma equipe (1:N).
- Uma inscrição vincula uma equipe a um campeonato em grupo. Uma inscrição individual vincula um usuário a um campeonato individual.
- Uma partida pertence a um campeonato e referencia dois participantes distintos e inscritos: duas equipes ou dois usuários, conforme o formato. O resultado pode ser preenchido depois da partida.
- Equipes vinculadas a inscrições, jogadores ou partidas têm exclusão protegida. Ao excluir um campeonato, suas partidas e inscrições são removidas.

Os escudos enviados no ambiente local ficam em `src/media/escudos/` e são servidos pelo Django com `DJANGO_DEBUG=1`.
