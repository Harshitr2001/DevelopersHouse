# Developers House

A Django web app where developers create a profile, list their skills, share projects, vote on each
other's work and send messages.

![Django](https://img.shields.io/badge/Django-5.2_LTS-092E20?logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-local-003B57?logo=sqlite&logoColor=white)
![Cloudinary](https://img.shields.io/badge/Cloudinary-image_uploads-3448C5?logo=cloudinary&logoColor=white)

![Developers page](screenshots/developers.png)

## Features

- Browse developers and search by name, intro or skill
- Browse projects and search by title, description, owner or tag
- Sign up, log in and edit your profile, picture and social links
- Add, edit and delete your own skills and projects, with cover images and tags
- Vote a project up or down with a comment, once per project and never on your own
- Send a message to a developer, as a member or as a visitor, and read yours in an inbox
- Manage everything from the Django admin site

## Screenshots

| Projects | Project page |
| --- | --- |
| ![Projects](screenshots/projects.png) | ![Project page](screenshots/project.png) |

| My profile | Inbox | Mobile |
| --- | --- | --- |
| ![My profile](screenshots/account.png) | ![Inbox](screenshots/inbox.png) | ![Mobile menu](screenshots/mobile.png) |

## Tech stack

Django 5.2 LTS with server-rendered templates, plain CSS and a few lines of JavaScript. SQLite locally,
PostgreSQL through `DATABASE_URL`. WhiteNoise serves static files, Gunicorn runs the app in production,
and Cloudinary stores uploaded images when its keys are set.

## Run it locally

You need Python 3.11 or newer; 3.12 is recommended. No external account is needed. Check yours with
`python3 --version`. If it is older and you have [uv](https://docs.astral.sh/uv/), use
`uv venv --python 3.12 --seed .venv` in place of the `python3 -m venv .venv` line.

```bash
git clone https://github.com/Harshitr2001/DevelopersHouse.git
cd DevelopersHouse

python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt

cp .env.example .env
.venv/bin/python -c "import secrets; print(secrets.token_urlsafe(50))"   # paste as SECRET_KEY in .env

.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_demo         # optional demo data
.venv/bin/python manage.py runserver 4121
```

Open http://127.0.0.1:4121. The commands name the virtual environment's Python in full, so they work
without activating it and ignore any shell alias. On Windows use `.venv\Scripts\python`.

`seed_demo` creates these logins. The password for each is `demo-pass-123`. The command refuses to run
unless `DEBUG` is on and no Cloudinary keys are set.

| Username | Role |
| --- | --- |
| `demo_asha` | Developer with projects and messages |
| `demo_rohan` | Developer |
| `demo_admin` | Admin, can also open `/admin/` |

## Environment variables

| Name | Needed | Purpose |
| --- | --- | --- |
| `SECRET_KEY` | Always | Signs sessions and forms |
| `DEBUG` | Local | `True` for local work. Off when missing |
| `ALLOWED_HOSTS` | Production | Comma-separated host names |
| `CSRF_TRUSTED_ORIGINS` | Behind an HTTPS proxy | Comma-separated origins, with `https://` |
| `DATABASE_URL` | Optional | PostgreSQL address. Empty means local SQLite |
| `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` | Production | Image uploads. Empty means the local `media/` folder |

The app stops at startup with a clear message when a required value is missing.

## Project layout

```text
developersHouse/   settings, root URLs, shared pagination and validators
users/             profiles, skills, messages, login and the seed_demo command
projects/          projects, tags and reviews
templates/         base page, shared partials and error pages
static/            CSS, JavaScript and the default avatar
```

## Commands

| Command | What it does |
| --- | --- |
| `.venv/bin/python manage.py test` | Runs the tests for accounts, ownership, messages, votes and search |
| `.venv/bin/ruff check .` | Lints the code |
| `.venv/bin/ruff format .` | Formats the code |
| `.venv/bin/python manage.py collectstatic` | Gathers static files for production |

## Known limits

- There is no password reset and no email sending.
- Login attempts are not rate limited.
- Visitors can message developers without proving who they are, so the inbox shows the name they typed.
- Replaced or deleted images stay in storage.
