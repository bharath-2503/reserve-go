# Reserve go

React 19 frontend, Django 5.2 JSON API and Django admin, MySQL 8.4 with InnoDB. All times use Asia/Kolkata and prices use INR. The six Chennai listings are fictional. Image sources are in photos.txt.

## Run locally on Windows

Install Python 3.12, Node.js 22 or 24 and MySQL 8.4. In MySQL Workbench run

    CREATE DATABASE reserve_go CHARACTER SET utf8mb4;

Open PowerShell in the extracted project directory containing manage.py.

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    Copy-Item .env.example .env
    .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(48))"
    notepad .env

Paste the generated value after SECRET_KEY= and enter your local MySQL user and password. Keep .env private. The example uses unencrypted loopback MySQL for local development only.

    .\.venv\Scripts\python.exe manage.py migrate
    .\.venv\Scripts\python.exe manage.py loaddata catalog
    .\.venv\Scripts\python.exe manage.py createsuperuser
    npm.cmd ci
    npm.cmd run build
    .\.venv\Scripts\python.exe manage.py collectstatic --noinput
    .\.venv\Scripts\python.exe manage.py runserver

On macOS/Linux use python3.12, .venv/bin/python, cp, npm and your text editor. Rebuild after editing src/main.jsx. Load catalog once on a new database, as reloading overwrites the six seed IDs.

Open http://127.0.0.1:8000/ and register with an email. Open http://127.0.0.1:8000/admin/ using the superuser credentials in a separate private window. Use Services to add, edit or delete listings. Deactivate listings that have booking history to preserve records. Select bookings and use the Actions dropdown to confirm or cancel them. Customers can refresh My bookings to see updates.

## Reservation rules

Each listing is one bookable unit, such as one room or one barber chair. Create separate listings for additional units. Capacity is the number of people in one reservation. Barber appointments last an hour from 09:00 through 18:00 start times. Halls use calendar days. Hotel checkout is exclusive. Pending and confirmed reservations block conflicts. A MySQL row lock serializes requests per listing. Cancellation releases the unit. Payment is handled at the venue. Saved items are local to the browser.

## Tests

Run the following using the local environment and a MySQL account allowed to create and drop test_reserve_go.

    .\.venv\Scripts\python.exe manage.py test

Tests cover concurrent reservations, overlaps, guest limits, authentication, CSRF, admin actions and cancellations.

## Deploy to Vercel

1. Create an empty hosted MySQL 8 database reachable from Vercel and your migration machine. Use a dedicated account, TLS and a trusted server certificate. Keep credentials out of the repository.
2. Point your private .env at that database. Set MYSQL_HOST, MYSQL_PORT, MYSQL_DATABASE, MYSQL_USER, MYSQL_PASSWORD and MYSQL_SSL=1. Set DEBUG=0 and generate a fresh SECRET_KEY. If a provider requires a custom CA, include only its public CA certificate in the project as provider-ca.crt and set MYSQL_CA=provider-ca.crt.
3. Run migrate, optionally loaddata catalog, and createsuperuser against that database using the commands above. The build never modifies your database.
4. From the project root run these commands and select your Vercel account and a new project.

       npx.cmd vercel login
       npx.cmd vercel link

5. In Vercel Project Settings → Environment Variables enter the same production settings from step 2, including SECRET_KEY. Set ALLOWED_HOSTS to the production hostname without https:// and any custom domains separated by commas. The code also accepts Vercel's assigned hostnames from system environment variables. Use a separate database for previews.
6. Deploy from the project root.

       npx.cmd vercel --prod

7. Open the returned URL. Verify registration and a reservation, then open /admin/ and confirm it. Check the customer history after refreshing. Copy the production URL for submission only after these checks.

vercel.json builds the frontend into public and routes the API, admin and static assets to api/index.py. WhiteNoise serves Django admin assets from installed packages. For real public use replace fictional listings, enable rate limits on login and registration, monitor database connections, and configure backups before inviting customers.
