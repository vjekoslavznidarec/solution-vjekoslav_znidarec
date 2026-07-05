# TicketHub

TicketHub je FastAPI middleware REST servis za rad sa support ticketima.

Aplikacija dohvaća početne podatke s DummyJSON servisa, pretvara vanjske `todo` zapise u interni model ticketa, sprema ih u lokalnu bazu podataka i omogućuje čitanje, pretraživanje, kreiranje i ažuriranje ticketa kroz REST API.

Svi read i write endpointi rade nad lokalnom bazom podataka. DummyJSON se koristi kao vanjski izvor za inicijalnu sinkronizaciju i autentifikaciju.

---

## Funkcionalnosti

### Osnovne funkcionalnosti

- dohvat `todos` i `users` podataka s DummyJSON-a
- transformacija `todo` zapisa u interne support tickete
- spremanje ticketa u lokalnu SQLite bazu
- asinkroni rad s bazom pomoću SQLAlchemyja
- Alembic migracije baze
- paginirani prikaz ticketa
- dohvat detalja ticketa s originalnim `source_json` podacima
- filtriranje ticketa po statusu i prioritetu
- pretraživanje ticketa po naslovu
- kreiranje novih ticketa
- djelomično ažuriranje ticketa pomoću `PATCH`

### Dodatne funkcionalnosti

- health-check endpoint
- statistika ticketa
- logging aplikacije
- in-memory rate limiting
- in-memory TTL cache za statistiku ticketa
- background sync job
- JWT autentifikacija preko DummyJSON auth servisa
- testovi pomoću pytesta
- provjera stila koda pomoću Ruffa
- Dockerfile i docker-compose setup
- GitHub Actions CI workflow

---

## Tehnološki stack

- Python 3.11
- FastAPI
- httpx
- Pydantic
- SQLAlchemy 2.x async
- SQLite
- Alembic
- pytest
- Ruff
- Docker

---

## Struktura projekta

```txt
src/
└── app/
    ├── api/
    │   └── routes/
    ├── cache/
    ├── clients/
    ├── core/
    ├── db/
    ├── dependencies/
    ├── middleware/
    ├── models/
    ├── schemas/
    ├── services/
    └── main.py

tests/
alembic/
.github/workflows/
```

Glavni dijelovi projekta:

- `api/routes/` sadrži FastAPI endpointove
- `services/` sadrži poslovnu logiku aplikacije
- `clients/` sadrži komunikaciju s vanjskim servisima
- `db/` sadrži konfiguraciju baze i database session
- `models/` sadrži SQLAlchemy modele
- `schemas/` sadrži Pydantic request i response modele
- `middleware/` sadrži middleware funkcionalnosti, npr. rate limiting
- `cache/` sadrži in-memory TTL cache
- `core/` sadrži osnovne konfiguracije aplikacije
- `tests/` sadrži testove
- `alembic/` sadrži migracije baze

---

## Pokretanje projekta lokalno

### 1. Kreiranje virtualnog okruženja

```bash
python -m venv .venv
```

### 2. Aktivacija virtualnog okruženja na Windows PowerShellu

```bash
.\.venv\Scripts\Activate.ps1
```

### 3. Instalacija dependencyja

```bash
pip install -r requirements.txt
```

### 4. Pokretanje migracija baze

```bash
alembic upgrade head
```

### 5. Pokretanje aplikacije

```bash
python -m uvicorn app.main:app --reload --app-dir src
```

Swagger dokumentacija dostupna je na:

```txt
http://127.0.0.1:8000/docs
```

---

## Environment varijable

Primjer konfiguracije nalazi se u `.env.example`.

```env
DATABASE_URL=sqlite+aiosqlite:///./tickethub.db
DUMMYJSON_BASE_URL=https://dummyjson.com
BACKGROUND_SYNC_ENABLED=true
BACKGROUND_SYNC_INTERVAL_SECONDS=1800
```

`BACKGROUND_SYNC_INTERVAL_SECONDS=1800` znači da se background sync pokreće svakih 30 minuta.

---

## Baza podataka

Aplikacija koristi SQLite bazu podataka.

Alembic se koristi za migracije baze.

Pokretanje migracija:

```bash
alembic upgrade head
```

Provjera trenutne migracije:

```bash
alembic current
```

---

## DummyJSON sinkronizacija

DummyJSON se koristi kao vanjski izvor početnih podataka.

Ručni sync endpoint:

```txt
POST /sync
```

Sinkronizacija radi sljedeće:

1. dohvaća `todos` s DummyJSON-a
2. dohvaća `users` s DummyJSON-a
3. povezuje `todo.userId` s korisnikom
4. pretvara svaki `todo` u interni Ticket model
5. sprema tickete u lokalnu bazu

Nakon sinkronizacije svi read i write endpointi rade nad lokalnom bazom, a ne direktno nad DummyJSON servisom.

---

## Transformacija podataka

Vanjski DummyJSON `todo` zapis pretvara se u interni ticket.

Primjer mapiranja:

```txt
todo.id        → ticket.id
todo.todo      → ticket.title
todo.completed → ticket.status
todo.userId    → ticket.assignee
```

Status se računa ovako:

```txt
completed = true  → closed
completed = false → open
```

Prioritet se računa deterministički prema ID-u ticketa:

```txt
id % 3 = 0 → low
id % 3 = 1 → medium
id % 3 = 2 → high
```

Originalni vanjski JSON čuva se u polju `source_json`.

Za tickete kreirane direktno kroz `POST /tickets`, `source_json` je `null` jer ti ticketi nemaju vanjski DummyJSON izvor.

---

## Autentifikacija

Autentifikacija je implementirana preko DummyJSON auth servisa.

Login endpoint:

```txt
POST /auth/login
```

Primjer request bodyja:

```json
{
  "username": "emilys",
  "password": "emilyspass"
}
```

Response sadrži `access_token`.

Zaštićeni endpointi zahtijevaju Bearer token:

```txt
Authorization: Bearer <access_token>
```

Zaštićeni endpointi:

```txt
POST /tickets
PATCH /tickets/{ticket_id}
POST /sync
```

Javni endpointi:

```txt
GET /health
GET /stats
GET /tickets
GET /tickets/{ticket_id}
GET /tickets/search
POST /auth/login
```

---

## API endpointi

### Health

```txt
GET /health
```

Vraća status aplikacije.

Primjer responsea:

```json
{
  "status": "ok"
}
```

---

### Tickets

```txt
GET /tickets
GET /tickets?status=open
GET /tickets?priority=high
GET /tickets?status=open&priority=high
GET /tickets/search?q=test
GET /tickets/{ticket_id}
POST /tickets
PATCH /tickets/{ticket_id}
```

`GET /tickets` vraća paginiranu listu ticketa.

Podržani query parametri:

```txt
status
priority
limit
offset
```

`GET /tickets/search?q=...` pretražuje tickete po naslovu.

`GET /tickets/{ticket_id}` vraća detalje ticketa, uključujući originalni `source_json`.

`POST /tickets` kreira novi ticket.

Primjer request bodyja:

```json
{
  "title": "Cannot log in",
  "description": "User cannot log in after password reset.",
  "status": "open",
  "priority": "high",
  "assignee": "ines"
}
```

`PATCH /tickets/{ticket_id}` djelomično ažurira postojeći ticket.

Primjer request bodyja:

```json
{
  "status": "closed"
}
```

Kod `PATCH` endpointa mijenjaju se samo polja koja su poslana u requestu.

---

### Sync

```txt
POST /sync
```

Pokreće sinkronizaciju podataka iz DummyJSON-a u lokalnu bazu.

Endpoint je zaštićen Bearer tokenom.

---

### Stats

```txt
GET /stats
```

Vraća statistiku ticketa.

Primjer responsea:

```json
{
  "total": 31,
  "by_status": {
    "open": 20,
    "closed": 11
  },
  "by_priority": {
    "low": 10,
    "medium": 11,
    "high": 10
  }
}
```

---

### Auth

```txt
POST /auth/login
```

Služi za prijavu korisnika i dobivanje Bearer tokena.

---

## Rate limiting

Rate limiting je implementiran kao in-memory sliding-window middleware.

Svaki klijent može napraviti najviše 60 requestova u 60 sekundi.

Ako se limit prekorači, API vraća:

```txt
429 Too Many Requests
```

Response sadrži i `Retry-After` header.

---

## Caching

Endpoint `/stats` koristi in-memory TTL cache.

Rezultat statistike sprema se u cache na 30 sekundi.

Cache se briše nakon promjene podataka, odnosno nakon:

```txt
POST /tickets
PATCH /tickets/{ticket_id}
POST /sync
```

Time se sprječava vraćanje zastarjele statistike nakon promjene ticketa.

---

## Background sync

Background sync job automatski sinkronizira tickete iz DummyJSON-a.

Kontrolira se pomoću environment varijabli:

```env
BACKGROUND_SYNC_ENABLED=true
BACKGROUND_SYNC_INTERVAL_SECONDS=1800
```

Ručni `/sync` endpoint ostaje dostupan.

---

## Logging

Aplikacijski logging zapisuje strukturirane logove u konzolu.

Logiraju se:

- HTTP metoda i path requesta
- HTTP status responsea
- vrijeme obrade requesta
- sync događaji
- kreiranje ticketa
- ažuriranje ticketa
- korištenje cachea
- rate-limit događaji
- greške tijekom obrade requesta

---

## Testovi

Pokretanje testova:

```bash
pytest
```

---

## Stil koda

Provjera stila koda:

```bash
ruff check src tests
```

Formatiranje koda:

```bash
ruff format src tests
```

---

## Docker

Build Docker imagea:

```bash
docker build -t tickethub .
```

Pokretanje pomoću Docker Composea:

```bash
docker compose up --build
```

Swagger dokumentacija nakon pokretanja dostupna je na:

```txt
http://127.0.0.1:8000/docs
```

---

## Makefile naredbe

```bash
make run
make migrate
make test
make lint
make format
make docker-build
make docker-run
```

Na Windowsu je za korištenje `make` naredbi potrebno imati instaliran `make`.

Iste radnje mogu se pokrenuti i ručno pomoću naredbi navedenih u ovom README-u.

---

## CI

Za CI se koristi GitHub Actions.

CI workflow instalira dependencyje, pokreće Ruff provjeru i pokreće pytest testove.

Workflow file:

```txt
.github/workflows/ci.yml
```

---

## Korištenje AI alata

Tijekom izrade projekta koristio sam ChatGPT kao pomoćni alat za ubrzanje razvoja, prvenstveno za generiranje početnog boilerplate koda, prijedlog strukture projekta i brže oblikovanje osnovnih FastAPI, SQLAlchemy i Pydantic komponenti.

AI nije korišten kao zamjena za razumijevanje zadatka, nego kao alat za ubrzavanje pisanja inicijalnih verzija koda. Generirani kod sam naknadno ručno pregledao, prilagodio zahtjevima zadatka, refaktorirao prema strukturi projekta, testirao kroz Swagger, pytest i Ruff te po potrebi ispravljao greške.

ChatGPT je korišten posebno za:

- brže oblikovanje početne strukture FastAPI aplikacije
- izradu početnih verzija Pydantic schema i SQLAlchemy modela
- pomoć pri oblikovanju servisnog sloja za tickete i DummyJSON sinkronizaciju
- prijedloge za testove, Docker, CI i README dokumentaciju
- pomoć pri debugiranju grešaka tijekom razvoja

Primjeri promptova korištenih tijekom razvoja:

```txt
I am building a FastAPI middleware service for a ticket management assignment.
The service must fetch todos and users from DummyJSON, transform todos into internal support tickets, store them in a local SQLite database using async SQLAlchemy, and expose REST endpoints only over the local database.
Propose a clean src-based project structure with routes, services, schemas, models, database session handling, and tests.
Do not put business logic directly inside route handlers.
```

```txt
Generate an initial FastAPI implementation for ticket read and write endpoints using async SQLAlchemy and Pydantic v2.
The API must support GET /tickets with pagination and optional status/priority filters, GET /tickets/{id}, GET /tickets/search?q=..., POST /tickets, and PATCH /tickets/{id}.
PATCH must update only the fields that are explicitly provided in the request body.
Keep the code modular, with database logic in a service layer and request/response validation in schemas.
```

```txt
Review this FastAPI project structure and suggest how to add production-style optional features required by the assignment: health-check endpoint, ticket statistics endpoint, logging, in-memory rate limiting, in-memory TTL caching for /stats, background sync job, and JWT authentication through DummyJSON /auth/login.
Avoid Redis, and make sure the features can be tested with pytest.
```

Svi AI-assisted dijelovi koda ručno su pregledani, prilagođeni zahtjevima projekta i testirani prije commita.

---

## Lokalna provjera prije predaje

Projekt je lokalno provjeren pomoću:

```bash
pytest
ruff check src tests
alembic upgrade head
alembic current
```

API endpointi su dodatno ručno provjereni kroz Swagger dokumentaciju.