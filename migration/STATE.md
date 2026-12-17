# Migration checkpoint

Status: Django version upgrades and Python runtime refresh verified.
Production cutover and security maintenance deliverables remain open.
Base: migración 8be282e. Integration: migración.
Work: upgrade/python-3.15-django-6.1.
Validated runtime: Django 6.1.4, Python 3.15.3, SQLite 3.40.1.

Confirm the runtime merge in git when resuming. Prior evidence is in HISTORY.md.
Consult PLAN.md for promotion, rollback and data gates.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. This historical snapshot has 4 users
and 3 Google associations. Keep actual data and credentials out of Git and test
output. Do not use the ignored checkout-root SQLite.

## Python 3.15 and dependency evidence

- CPython changed from 3.14.11 to 3.15.3 on slim Bookworm. Django 6.1
  supports Python 3.15 as of 6.1.3. PyPI metadata checked 2026-12-17:
  all 22 requirements were already pinned to their latest stable releases
  compatible with Python 3.15.3, including Django 6.1.4 and the social-auth
  pair 8.3.0 / 7.4.0. pip 26.3.1 and Gunicorn 27.0.1 were also current.
- Docker installed the full pinned set and pip check passed. An in-image
  check confirmed all installed pins and a Pillow JPEG/PNG round trip.
- 21 Django tests and 6 fingerprint tests passed, including simulated
  Google OAuth, admin, permissions, uploads, PDF generation and local mail.
  System checks, migration drift and HTTP checks passed.
- Baseline image acordemos-stage-baseline:django-6.1.4-python-3.14.11
  verified as Django 6.1.4 / Python 3.14.11 / SQLite 3.40.1. Image ID
  sha256:0a4cd52bf22168dbb0530cde3d045a6de49bb1984847ab3e1510a51781a1f785.
- Docker evidence in .migration-results:
  - Fresh install: acordemos-check-6cc928c62ebe.
  - Upgrade from Python 3.14.11: acordemos-check-3bdabbcfea26.
  - Private backup copy: acordemos-check-9c2fcd1f747a.
- The historical copy preserved 4 users, 3 Google associations, password
  hashes, permissions and the attachment. All 31 protected tables and media
  were verified through container recreation. Source digest matched. The copy
  gained 30 expected framework view permissions without assigning new grants.
- Sources: https://docs.djangoproject.com/en/6.1/releases/6.1/ and
  https://www.python.org/downloads/release/python-3153/.

## Remaining work before final promotion

Retain the validated WSGI image. Rehearse a recent consistent database and
media snapshot, validate actual Google OAuth and SMTP in staging, and finish
the one-time migration, rollback and maintenance procedures from PLAN.md.
Keep the existing volume identity.

Django 6.1 deprecates legacy email configuration in favor of MAILERS. The
existing backend passed local tests. Review that change for a future upgrade.
Google email remains a mutable identifier retained for historical access.
Before changing to stable subjects, collect verified subject evidence or plan
explicit re-linking. Do not enable unverified matching.
