# Migration checkpoint

Status: Django 6.0 stage verified. Overall migration incomplete.
Base: migración 5d83623. Integration: migración. Work: upgrade/django-6.0.
Validated runtime: Django 6.0.11 and Python 3.14.11.
Next target: Django 6.1.latest on upgrade/django-6.1.

Confirm the Django 6.0 merge in git when resuming. Start the next stage from
integration when the user asks to continue. Earlier evidence is in
migration/HISTORY.md.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. This historical snapshot has 4 users
and 3 Google associations. Keep actual data and credentials out of Git and test
output. Do not use the ignored checkout-root SQLite.

## Django 6.0 evidence

- Baseline acordemos-stage-baseline:django-5.2.20-python-3.14.11 verified as
  Django 5.2.20 / Python 3.14.11 / SQLite 3.40.1. Image ID
  sha256:1092777bfa3e422adc9e4c13bf75a0e26c514d50370c655a4e20689ed6664f2d.
- Pinned Django 6.0.11. Python 3.14.11 and SQLite 3.40.1 are compatible.
  Existing asgiref, sqlparse and other dependencies passed pip check. Kept
  the explicit AutoField setting to preserve the original primary key type
  across Django 6.0's default change. No application changes or new app
  migrations were required.
- 21 Django tests and 6 fingerprint tests passed. The suite covers simulated
  Google OAuth, linked account reuse, CSRF-protected login and logout, admin
  permissions, workflows, file uploads, PDF generation and local email.
- Docker evidence in .migration-results:
  - Fresh install: acordemos-check-ff2cea60808d.
  - Upgrade from Django 5.2.20: acordemos-check-3313e4b95b49.
  - Private backup copy: acordemos-check-f48f34750bc9.
- The historical SQLite copy preserved 4 users, 3 Google associations,
  password hashes, permissions and the historical attachment. Verified the 31
  protected tables, Google identifier keys and media after container recreation.
  The source digest matched. Only 30 expected framework view permissions were
  added to the old copy, with no new grants to users.
- Sources: https://docs.djangoproject.com/en/6.0/releases/6.0/,
  https://docs.djangoproject.com/en/6.0/releases/6.0.11/, and
  https://pypi.org/pypi/Django/6.0.11/json.

## Next-stage instructions

Retain the Django 6.0 WSGI image before upgrading. Review Django 6.1 release
notes and Python, SQLite and dependency constraints. Repeat the three Docker
rehearsals from PLAN.md while preserving the Compose and volume identity.

Google email remains a mutable identifier retained for historical access.
Before changing to stable Google subjects, collect verified subject evidence or
plan an explicit re-linking workflow. Do not enable unverified matching.
Real browser Google OAuth, SMTP and a rehearsal using a recent production
snapshot remain staging gates for cutover. The verifier test container can
emit staticfiles.W004 before its disposable media directory exists. The
Docker runtime checks verify static files and media.
