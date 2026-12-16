# Migration checkpoint

Status: Django 3.2 stage verified. Overall migration incomplete.
Base: migración 9dd2a8d. Integration: migración. Work: upgrade/django-3.2.
Validated runtime: Django 3.2.25 and Python 3.8.20.
Next target: Django 4.0.latest on upgrade/django-4.0.

Confirm the Django 3.2 merge with git log when resuming. Start the next stage
from the integration branch after the user asks to continue. Prior-stage
evidence is in migration/HISTORY.md.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. It is a historical November snapshot
with 4 users. Do not use the ignored checkout-root SQLite, which has one user
and empty application tables. Keep real data and credentials out of Git and
test output.

## Django 3.2 evidence recorded 2026-12-16

- Baseline image acordemos-stage-baseline:django-3.1.14 was checked with
  python -m django --version. Image ID
  sha256:1cd154d6f732e0c83df74400f4018e99955a0727afaa3b0df2d8c1189c7daaa4.
- Django 3.2 automatically discovers the existing AppConfig. Its old name
  pointed at the project package. The app now declares Apps.Acordemos as its
  full module path and keeps the Acordemos app label. DEFAULT_AUTO_FIELD is
  explicitly AutoField to preserve the implicit primary key type.
- All three local Docker rehearsals passed Django checks, migration drift
  checks, pip check, 18 Django tests and 4 fingerprint tests. No new app
  migrations or app schema changes were required.
- Test logs under .migration-results:
  - Fresh install: acordemos-check-f1979b95eeca.
  - Upgrade from the Django 3.1.14 image: acordemos-check-1b3eeb7b3d85.
  - Historical private SQLite/media copy: acordemos-check-a1d26ba120cd.
- In the private rehearsal, the verifier preserved original values in all 31
  protected tables, 4 users, password hashes, permissions, Google associations
  and the historical attachment. It allowed 30 missing framework view
  permissions to be added, with no grants to existing users. The source digest
  matched and the data and media passed validation after container recreation.
- Source: https://docs.djangoproject.com/en/3.2/releases/3.2/ and
  https://docs.djangoproject.com/en/3.2/releases/3.2.25/.

## Next-stage instructions

Tag the validated Django 3.2 WSGI image before editing. Use the fresh rehearsal
image acordemos-check-f1979b95eeca-django:latest if still available and verify
its version. Otherwise build it from the integration source before upgrading.

Django 4.0 requires checking social-auth compatibility first. Current
social_django uses django.conf.urls.url and default_app_config, and the OAuth
flow emits a django.utils.http.urlquote deprecation. Verify a compatible
social-auth app/core pair, installed app label, migration graph, provider/UID
mappings and the exact Google callback. Check Python compatibility before
changing the base image. The older dependencies still emit collections and
defusedxml.cElementTree warnings.

Repeat the fresh, previous-image and private-backup checks from PLAN.md.
Keep the single compose.yaml and the deployed volume identity. Django 3.2
and Python 3.8 are intermediate runtimes. Real browser OAuth, SMTP and a
rehearsal on a recent production snapshot remain final staging gates.
