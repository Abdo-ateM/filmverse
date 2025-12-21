# FilmVerse

A simple film review & recommendation web app built with **Flask + SQLite** following the **MVC** pattern.

## Quick Start (Local)
```bash
python -m venv venv
source venv/bin/activate  # mac/linux
pip install -r requirements.txt

# initialize database + seed sample films + seed admin user
flask --app app.py init-db

flask --app app.py run
```

Open: http://127.0.0.1:5000

## Docker (Phase 5)
```bash
docker compose up --build
```
Open: http://127.0.0.1:5000

## Admin (Basic Content Management)
- Email: `admin@filmverse.com`
- Password: `admin123`

Admin panel: `/admin`

## Tests
```bash
pytest -q
```
