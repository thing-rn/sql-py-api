# Local Python and SQL Server development

This workspace runs Python 3.12 and SQL Server 2022 Developer in Docker Desktop.
VS Code attaches to the Python container; the SQL Server port is published only
on this computer. The Developer edition is for development and testing, not
production.

## Requirements

- Windows 11 with Docker Desktop using Linux containers, and VS Code.
- An Intel/AMD x86-64 processor (SQL Server Linux containers aren't supported
  on Windows ARM devices).
- VS Code extensions: Dev Containers (Microsoft) and the extensions suggested
  by this workspace.
- Docker Desktop must be running.

Python runs inside the dev container, so a separate Windows Python installation
is not required.

## First-time setup

1. In PowerShell, from this folder, create your local settings:

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```

2. Read the [SQL Server container licensing guidance](https://learn.microsoft.com/en-us/sql/linux/install-upgrade/quickstart-install-docker?view=sql-server-ver16).
   Set `ACCEPT_EULA=Y` in `.env` only if you accept them; it is intentionally
   blank by default so Compose won't start SQL Server before you make that
   choice. Change `MSSQL_SA_PASSWORD` to a unique password with at least 8
   characters, including uppercase and lowercase letters, a number, and a
   symbol. Avoid `$` in this password because Compose uses it for variable
   interpolation. Keep `.env` private; it is excluded from Git.

3. Start the services:

   ```powershell
   docker compose up --build -d
   docker compose ps
   ```

   Wait until `sqlserver` reports `healthy`. The first image build and database
   startup can take several minutes.

4. Open this folder in VS Code. Install the **Dev Containers** extension if
   prompted, then run **Dev Containers: Reopen in Container** from the Command
   Palette (`Ctrl+Shift+P`). VS Code builds/starts the containers and selects
   Python 3.12 in the `app` container.

   To prevent VS Code from reopening the previous windows automatically, open
   **Preferences: Open User Settings (JSON)** from the Command Palette and set:

   ```json
   "window.restoreWindows": "none"
   ```

   This is a user-level VS Code setting, not a workspace setting. VS Code
   doesn't provide a built-in prompt to choose from previously used containers
   when it starts; use **Dev Containers: Attach to Running Container...** to
   choose a running container.

5. In the VS Code terminal (or PowerShell), run the Python sample:

   ```powershell
   docker compose exec app python src/01-database-inatialization/main.py
   ```

   It checks the SQL Server connection, creates a separate database named
   `PythonDev` if needed, and creates `dbo.Contacts` if it doesn't exist. The
   table has an automatically numbered `id`, required `name` and `email`,
   optional `city`, and an automatically filled `created_at`. Running it again
   is safe: it won't replace the database or erase existing table data.

   Run the tests with:

   ```powershell
   docker compose exec app python -m pytest
   ```

## SQL Server connection

The sample app connects to `sqlserver,1433` from inside Docker, using the `sa`
password in `.env`. From VS Code, open the Command Palette (`Ctrl+Shift+P`) and
choose **MS SQL: Connect**. Use these settings:

- Server: `localhost,1434`
- Authentication: **SQL Login**
- User: `sa`
- Password: the `MSSQL_SA_PASSWORD` value from `.env`
- Database: `PythonDev`
- Encrypt: **Yes**
- Trust server certificate: **Yes** (for this local development container)

These settings connect to the bundled SQL Server 2022 Developer container, not
to SQL Express. The Python app uses ODBC Driver 18 and reads its server and port
from `DB_SERVER` and `DB_PORT`, so it can connect to SQL Express when that
instance has TCP/IP enabled, a reachable fixed TCP port, and the app's
environment is configured with that host and port. SSMS is a separate client;
being able to connect with SSMS does not by itself test the app's connection.

After connecting, open a new SQL query and run:

```sql
SELECT TOP (10) id, name, email, city, created_at
FROM dbo.Contacts;
```

The table will be empty until you add rows. The SQL Server container uses a
persistent Docker volume.

## Common commands

```powershell
docker compose logs -f sqlserver     # Follow database startup/logs
docker compose stop                  # Stop services; preserve database files
docker compose up -d                 # Start services again
docker compose down                  # Remove containers; preserve database files
```

To permanently remove the database and all its data, run
`docker compose down --volumes`. This is destructive.

## Project files

- `app.py` — connects to SQL Server and creates the sample database and table.
- `tests/` — fast tests that do not require a running database.
- `compose.yaml` — Python development container and SQL Server.
- `.devcontainer/` — VS Code Dev Container configuration.
