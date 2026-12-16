# Migration checkpoint

Status: Python 3.11 runtime and dependency refresh verified. Overall Django
migration incomplete.
Base: migración 4cae070. Integration: migración.
Work: upgrade/python-3.11-django-4.1.
Validated runtime: Django 4.1.13 and Python 3.11.18.
Next Django target: Django 4.2.latest on upgrade/django-4.2.

Confirm the runtime merge in git when resuming. Start the next stage from
integration when the user asks to continue. Prior evidence is in migration/HISTORY.md.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. It contains 4 users and 3 Google
associations. Keep production data and credentials out of Git and test output.
Do not use the ignored checkout-root SQLite.

## Python 3.11 and dependency evidence

- Python 3.11 is the highest Django 4.1 supports; pinned 3.11.18 on the
  existing slim Bookworm base. Gunicorn 27.0.1 and pip 26.3.1 are pinned in
  Dockerfile. The CI host Python runs the verifier; the app runs in Docker.
- Kept Django 4.1.13 and refreshed compatible requirements including Pillow
  13.0.0, ReportLab 5.1.3 and the HTTP/crypto/SQL stack. Pinned Django's
  asgiref dependency. defusedxml, python3-openid and requests-oauthlib remained
  at their available compatible releases.
- social-auth-app-django 5.4.3 accepts Django 4.1 and requires social-auth-core
  ~=4.4, so pinned core 4.9.1. The next app series requires a newer Django.
  The Google callback and legacy account reuse pass with mocked Google.
- Passed system checks, migration drift check, pip check, 19 Django tests,
  5 fingerprint tests, and an in-image JPEG/PNG write/read smoke check.
  The previous-stage database required no schema migrations.
- Docker evidence in .migration-results:
  - Fresh install: acordemos-check-d3ff099d71b2.
  - Upgrade from Django 4.1.13 / Python 3.8.20: acordemos-check-b92d424e6462.
  - Private backup copy: acordemos-check-be72bf6582ce.
- Old image: acordemos-stage-baseline:django-4.1.13-python-3.8.20, ID
  sha256:30c587435e2b2f8299c6c695f93966ff033ed1217eabdc5766c73deea4ac426e.
- The historical SQLite copy preserved all 4 users, 3 Google associations,
  password hashes, permissions and the historical attachment. The verifier
  checked 31 protected tables and persisted data and media after recreation.
  The source digest matched and only 30 expected framework view permissions
  were added to the copy, with no grants to users.
- Sources: https://docs.djangoproject.com/en/4.1/releases/4.1/,
  https://www.python.org/downloads/release/python-31118/,
  https://pypi.org/pypi/social-auth-app-django/5.4.3/json,
  https://pypi.org/pypi/social-auth-core/4.9.1/json.

## Next-stage instructions

Preserve the newly validated WSGI image for the upgrade rehearsal. Review Django
4.2 release notes and Python/dependency compatibility. Repeat all three rehearsals
from PLAN.md, keeping the existing Compose and volume identity.

Before Django 5.0 convert Django LogoutView callers from GET to CSRF-protected
POST and remove deprecated USE_L10N while preserving localized display. Review
the python3-openid defusedxml warning when the dependency window allows it.
Django 4.1 is an intermediate runtime. Before final cutover, validate real
Google OAuth and SMTP in staging and repeat with a recent production snapshot.
