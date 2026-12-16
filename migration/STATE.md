# Migration checkpoint

Status: Django 5.1 stage verified. Overall migration incomplete.
Base: migración 3c6f6c3. Integration: migración. Work: upgrade/django-5.1.
Validated runtime: Django 5.1.15 and Python 3.11.18.
Next target: Django 5.2.latest on upgrade/django-5.2.

Confirm the Django 5.1 merge in git when resuming. Start the next stage from
integration when the user asks to continue. Earlier evidence is in
migration/HISTORY.md.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. This historical snapshot has 4 users
and 3 Google associations. Keep actual data and credentials out of Git and test
output. Do not use the ignored checkout-root SQLite.

## Django 5.1 evidence

- Baseline acordemos-stage-baseline:django-5.0.14-python-3.11.18 verified as
  Django 5.0.14 / Python 3.11.18 / SQLite 3.40.1. Image ID
  sha256:1167414a5734e5ad6f2bafbdce0bd8b35a21a83e2d023bb3e25776576e1dfae1.
- Django 5.1.15 is the latest patch in the 5.1 series. Python 3.11 is supported
  and SQLite 3.40.1 meets the SQLite 3.31.0 minimum. The existing pins for
  asgiref, sqlparse and other dependencies pass pip check. The installed
  social-auth pair still passes simulated Google OAuth and linked account reuse.
- 20 Django tests and 5 fingerprint tests passed. System checks and migration
  drift checks passed. No application changes or new app migrations were
  required. Uploads, PDFs, local mail, permissions and POST logout passed.
- Docker evidence in .migration-results:
  - Fresh install: acordemos-check-4ee27cfa0007.
  - Upgrade from Django 5.0.14: acordemos-check-c6555784796a.
  - Private backup copy: acordemos-check-a18660629741.
- The historical SQLite copy preserved 4 users, 3 Google associations,
  password hashes, permissions and the historical attachment. Verified 31
  protected tables and media through recreation. The source digest matched.
  The old copy gained the 30 expected framework view permissions without
  assigning any new grants to users.
- Sources: https://docs.djangoproject.com/en/5.1/releases/5.1/,
  https://docs.djangoproject.com/en/5.1/releases/5.1.15/, and
  https://pypi.org/pypi/Django/5.1.15/json.

## Next-stage instructions

Retain the Django 5.1 WSGI image before upgrading. Review Django 5.2 release
notes, Python and SQLite requirements, and supported social-auth releases.
Re-evaluate the social-auth app/core pairing for production support before
final promotion, including upstream changes to association identifiers and
their data migrations. Repeat the three Docker rehearsals from PLAN.md while
preserving the Compose and volume identity.

Django 5.1 is an intermediate, unsupported runtime. Real browser Google OAuth,
SMTP and a rehearsal using a recent production snapshot remain staging gates.
