# Setup and Deployment

## 1. Development Environment

Current target environment:

- Operating system: Windows on ThinkPad W530.
- IDE: Not fixed as a project requirement.
- Python: 3.15.3 (verified).
- Django: 6.1.4 (verified).
- Bun: 1.5.0 (verified).
- Node.js: 26.15.1 (verified).
- Tailwind CSS: 4.3.5 (verified).
- HTMX: 2.0.11 (verified).
- Virtual environment: .venv.

## 2. Activate Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

## 3. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 4. Build Frontend CSS

Install frontend dependencies using the Bun lockfile, then build CSS:

```powershell
bun install
bun run build:css
```

## 5. Run Database Migrations

```powershell
python manage.py migrate
```

## 6. Create Administrative Account

```powershell
python manage.py createsuperuser
```

## 7. Run Development Server

```powershell
python manage.py runserver
```

Default local address:

http://127.0.0.1:8000/

## 8. Configuration

Required configuration will be documented as integrations are introduced.

Never place API credentials directly in source code.

## 9. Database

SQLite is used for initial development.

Any migration to PostgreSQL must include documented configuration, migrations and verification.

## 10. Deployment

Production deployment configuration is not yet established. Do not treat the Django development server as a production server.
