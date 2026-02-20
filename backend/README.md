# Backend setup

To apply schema changes and load the sample Burkina-style curriculum, run the following from the `backend/` folder:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py seed_curriculum
```

Notes:
- The `seed_curriculum` command will create levels (Primaire, College, Lycee), subjects for each level, and two simple lessons per subject if none exist.
- If you already have data you want to preserve, review the command before running it in production.

## Configuration IA (OpenAI)

Les endpoints IA utilisent l API Responses d OpenAI cote serveur uniquement:
- `POST /api/ai/explain/`
- `POST /api/ai/hint/`
- `POST /api/ai/generate/` (admin uniquement)

Ajoutez ces variables dans `backend/.env`:

```bash
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

Important:
- Ne jamais exposer la cle API dans le frontend.
- Sans `OPENAI_API_KEY`, les endpoints IA retourneront une erreur de service.

## Test rapide Auth (curl)

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ -H "Content-Type: application/json" -d "{\"username\":\"demo_student\",\"password\":\"Demo12345@\"}"
```
