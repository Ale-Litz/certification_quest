# Trilha — plataforma adaptativa de estudos para certificações

Estrutura inicial do projeto descrito em [`CLAUDE.md`](./CLAUDE.md): uma
plataforma que estuda o histórico de respostas do usuário para gerar
sessões de estudo personalizadas, com priorização por desempenho e
revisão espaçada.

## Stack

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy, SQLite
- **Frontend:** React + TypeScript, Vite
- **Infra:** Docker Compose (opcional, para rodar tudo junto)

## Estrutura do monorepo

```text
study-platform/
├── backend/
│   ├── app/
│   │   ├── domain/            # regras de negócio, sem dependência de framework
│   │   │   ├── entities/      # dataclasses (Provider, Question, UserAnswer, ...)
│   │   │   ├── repositories/  # interfaces abstratas
│   │   │   └── services/      # PerformanceService, QuestionSelectionService,
│   │   │                      # SpacedRepetitionService, SessionGeneratorService
│   │   ├── infrastructure/
│   │   │   └── db/            # modelos SQLAlchemy + implementações dos repositórios
│   │   ├── api/v1/            # routers FastAPI (fino, delega tudo ao domínio)
│   │   └── core/               # config e segurança (JWT, hash de senha)
│   ├── scripts/seed.py         # popula um provedor/certificação de exemplo
│   └── tests/                  # testes dos serviços de domínio (20 testes)
├── frontend/
│   └── src/
│       ├── pages/               # Login, seleção de provedor/certificação,
│       │                        # sessão de estudo, desempenho
│       ├── components/          # AppShell, RequireAuth
│       └── api/client.ts        # cliente HTTP tipado
└── infra/docker-compose.yml
```

Essa separação segue diretamente os "Princípios de arquitetura" do
CLAUDE.md: a lógica de seleção de perguntas, cálculo de desempenho,
priorização, revisão espaçada e geração de sessões vive inteiramente em
`app/domain/services`, sem tocar em FastAPI, SQLAlchemy ou React — por
isso é testável isoladamente (ver `backend/tests`).

## Rodando localmente

### Backend

```bash
cd backend
pip install -r requirements.txt
python -m scripts.seed        # opcional: cria dados de exemplo (AWS SAA-C03)
uvicorn app.main:app --reload
```

A API sobe em `http://localhost:8000`. Documentação interativa em
`http://localhost:8000/docs`.

Rodar os testes:

```bash
cd backend
pytest
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

O frontend sobe em `http://localhost:5173` e faz proxy de `/api` para o
backend em `http://localhost:8000` (configurado em `vite.config.ts`).

### Com Docker Compose

```bash
cd infra
docker compose up --build
```

## O que já está implementado

- Cadastro/login com JWT.
- Seleção de provedor → certificação.
- Registro de respostas **sem sobrescrever histórico** (cada tentativa é
  uma linha nova em `user_answers`).
- Cálculo de desempenho por pergunta, tema e certificação — sempre
  derivado do histórico, nunca duplicado.
- Revisão espaçada (variação simplificada do SM-2), isolada em
  `SpacedRepetitionService`.
- Seleção de perguntas por prioridade (não aleatória): pesa erro
  recente, frequência de erro, desempenho do tema e atraso de revisão,
  com amostragem ponderada e distribuição entre temas — perguntas
  dominadas nunca somem completamente.
- Geração de sessão de estudo ponta a ponta, exposta via API e
  consumida pelo frontend.

## O que fica para depois (por design)

Conforme a seção "Evolução futura" do CLAUDE.md, isto **não** foi
implementado agora, de propósito: dashboard avançado de desempenho,
administração de perguntas, importação de bancos de questões, geração
de perguntas com IA, planos de estudo personalizados. A arquitetura em
camadas foi pensada para acomodar esses itens sem refatoração
estrutural quando forem solicitados.

## Próximos passos sugeridos

1. Cadastrar mais provedores/certificações/perguntas (hoje só existe o
   script de seed com 2 perguntas de exemplo).
2. Adicionar Alembic para migrações versionadas quando o esquema
   começar a evoluir em produção (hoje usa `create_all` para simplicidade).
3. Endpoint de administração de conteúdo (cadastro de perguntas via API
   em vez de script).
