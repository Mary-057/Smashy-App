# Smashy Project

Smashy is a Django-based task management application. I built it so I could manage personal tasks alongside team projects without mixing data up. It uses a multi-tenant workspace architecture where a user can switch between different isolated workspaces.

## Features

- Workspaces & Members: Users can create workspaces and invite other users. It uses a Many-to-Many bridge table (WorkspaceMember) to handle permissions and roles.
- Projects & Tasks: Standard one-to-many structure tracking tasks inside projects.
- Background Jobs: Integrated APScheduler to run background cron jobs without needing an external queue like Celery. It polls the database every 5 minutes and flags tasks approaching their deadlines (24hr or 1hr).
- Timezone Handling: Hard-coded timezone configurations to prevent mismatches between browser `<input type="datetime-local">` submissions and backend UTC logic.
- Progress Tracking: Dynamic `@property` decorators calculate project progress ratios on the fly directly from the database to avoid state-sync issues.

## Tech Stack

- Python 3 / Django
- SQLite (local dev)
- TailwindCSS (via CDN)
- APScheduler

## Running the project locally

1. Clone the repository and navigate into the directory.
2. Set up your virtual environment: `python -m venv venv` and activate it.
3. Install dependencies: `pip install -r requirements.txt`
4. Run migrations to setup the database: `python manage.py makemigrations` and `python manage.py migrate`
5. Start the server: `python manage.py runserver`

The server runs on `localhost:8000` and the background scheduler initializes automatically on boot.
