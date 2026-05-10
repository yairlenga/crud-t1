# License & Access Manager

LAM is implemented as a Django app using SQLite, Django templates, and Django Admin.

## Spec

The split specification lives in `SPEC/`:

- `01-data-model.md`
- `02-system-tables.md`
- `03-entities.md`
- `04-workflow.md`
- `05-ui.md`

## Setup

Create a virtual environment and install Django:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Initialize the SQLite database:

```sh
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_lam
```

Run the app:

```sh
.venv/bin/python manage.py runserver 127.0.0.1:8000
```

Open:

```text
http://127.0.0.1:8000
```

The regular app requires a Django login. The seed command creates this
development user:

```text
username: admin
password: admin
```

## Admin

Django Admin is available at:

```text
http://127.0.0.1:8000/admin/
```

The seed command creates a development superuser:

```text
username: admin
password: admin
```

## Verification

Run:

```sh
.venv/bin/python manage.py check
.venv/bin/python manage.py shell -c "from django.test import Client; print(Client().get('/').status_code)"
```
