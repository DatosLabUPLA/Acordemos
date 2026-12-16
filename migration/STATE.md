# Migration checkpoint

Status: Django 5.2 LTS and Python 3.14 stage verified. Overall migration incomplete.
Base: migración a46615c. Integration: migración. Work: upgrade/django-5.2.
Validated runtime: Django 5.2.20 and Python 3.14.11.
Next target: Django 6.0.latest on upgrade/django-6.0.

Confirm the Django 5.2 merge in git when resuming. Start the next stage from
integration when the user asks to continue. Earlier evidence is in
migration/HISTORY.md.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. This historical snapshot has 4 users
and 3 Google associations. Keep actual data and credentials out of Git and test
output. Do not use the ignored checkout-root SQLite.

## Django 5.2 and Python 3.14 evidence

- Baseline acordemos-stage-baseline:django-5.1.15-python-3.11.18 verified as
  Django 5.1.15 / Python 3.11.18 / SQLite 3.40.1. Image ID
  sha256:c537f415ebfdd33e6d7320ad1d78f344c488bd38b4438236d3d38b45723ad899.
- Pinned Django 5.2.20 and Python 3.14.11, the latest patch of the highest
  Python series supported by Django 5.2. Kept slim Bookworm. The installed
  runtime uses SQLite 3.40.1. Verified the existing compatible pins and updated
  social-auth-app-django to 8.3.0 and social-auth-core to 7.4.0. pip check
  passed. Gunicorn, Pillow and ReportLab continued to work. An in-image
  JPEG/PNG round trip passed.
- The Google sign-in form now submits a CSRF-protected POST. The public
  callback remains /auth/google/callback. Userinfo uses the upstream Google
  backend so it requires a verified email. The snapshot has three email UIDs
  and no saved Google subjects, so the current and historical identifier key
  is explicitly email to preserve those links. No unverified legacy UID
  migration override was enabled. The mocked flow still reuses a linked user.
- The upstream social_django migrations 0017–0022 run on the prior image DB
  and the historical backup. The verifier permits adding the correct
  identifier-key metadata and still checks existing UIDs, owners and metadata,
  plus exact stored state after container recreation. It runs shell at
  verbosity 0 to avoid mixing auto-import diagnostics with JSON.
- All three rehearsals passed 21 Django tests, 6 fingerprint tests, system
  checks, migration drift checks, pip check and HTTP checks.
  - Fresh install: acordemos-check-1bb69e1a9f97.
  - Upgrade from Django 5.1.15 and Python 3.11.18: acordemos-check-21329fc169ec.
  - Private backup copy: acordemos-check-ed299c5b5509.
- Verified 31 protected tables and media through recreation. The historical
  SQLite copy preserved 4 users, 3 Google associations, password hashes,
  permissions and the historical attachment. The source digest matched.
  The old copy gained 30 expected framework view permissions without grants
  to existing users.
- Sources: https://docs.djangoproject.com/en/5.2/releases/5.2/,
  https://docs.djangoproject.com/en/5.2/releases/5.2.20/,
  https://www.python.org/downloads/release/python-31411/, and
  https://python-social-auth.readthedocs.io/en/latest/configuration/django.html.

## Next-stage instructions

Retain the Django 5.2 WSGI image before upgrading. Review Django 6.0 release
notes, Python and SQLite requirements, and social-auth constraints. Repeat the
three Docker rehearsals while preserving the Compose and volume identity.

Google email remains a mutable identifier retained for historical access.
Before changing to stable Google subjects, collect verified subject evidence
or plan an explicit re-linking workflow. Do not enable unverified matching.
Real browser Google OAuth, SMTP and a recent production snapshot remain
staging gates. The verifier test container can report staticfiles.W004 when
its disposable media directory has not yet been created. Normal runtime
prepares it, and the Docker HTTP checks verify static files and media.
