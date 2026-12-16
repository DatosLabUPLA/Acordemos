# Migration checkpoint

Status: Django 2.2 stage complete. Overall migration incomplete.
Base: migración 04a5c84. Integration: migración. Work: upgrade/django-2.2.
Target for this stage: Django 2.2.28, Python 3.5.10.
Next target after successful merge: Django 3.0.latest on upgrade/django-3.0.

Integration protocol for this checkpoint: commit on upgrade/django-2.2 and
merge --no-ff into migración. Confirm the resulting merge with git log before
continuing. Next task when requested: create upgrade/django-3.0 from migración.
Do not repeat completed checks unless source changes or a new failure warrants it.

Private backup available locally under %LOCALAPPDATA%/DatosLab/Acordemos/
20261114-213136/backup/GestorAcuerdos.sqlite3, with media sibling. It contains
4 users and legacy application data. The ignored checkout-root SQLite has one
user and empty application tables. The backup is a November snapshot and is
not asserted to represent current production. Do not print user identities.

Prior-stage evidence is in migration/HISTORY.md. Read it only when investigating
a regression or reconstructing a previous baseline.

## Django 2.2 evidence recorded 2026-12-15

- Created upgrade/django-2.2 from integration merge 04a5c84. Preserved baseline
  acordemos-stage-baseline:django-2.1.15, verified Django 2.1.15,
  image sha256:d121d80c50404f0cddd3be5229a6783d4c1bf437bfa944e8cc3bc356cc96f173.
- Django 2.2.28 / Python 3.5.10. Added sqlparse==0.4.4, required by Django 2.2
  and compatible with this temporary Python version. Existing OAuth/PDF/image
  dependency pins pass tests and pip check. No application model changes or
  new application migration files needed.
- 17 Django functional tests and 4 fingerprint tests pass. Added group-name
  validation at 150 characters, with 151 rejected. Existing authentication,
  readonly/change admin access, workflows, uploads, email and PDF tests pass.
- Fresh installation passed at .migration-results/acordemos-check-9b27765c68d8.
- Genuine 2.1.15 -> 2.2.28 rehearsal passed at
  .migration-results/acordemos-check-7732d0e21593, including auth.0010 group-name
  schema update and auth.0011 proxy-permission migration. Existing group,
  membership, direct grants and group grants retain their IDs and row hashes.
- Private legacy SQLite/media rehearsal passed at
  .migration-results/acordemos-check-7c0040121cbd. All values/counts of 31 protected
  tables retained, including 4 users and Google associations. Only 30 missing
  framework view permissions were added under the existing strict policy.
  Source file digest unchanged; SQLite integrity and foreign keys passed.
- Both restored rehearsals preserve database/media through container recreation.
  Nginx home/admin/static/media checks passed, database download returned 404,
  absent database returned 503. Disposable resources were cleaned up by runner.
- Added pip check to every subsequent full rehearsal. No broken requirements.
- Moved earlier completed evidence into HISTORY.md to keep restart context short.
- Remaining warning: social_django JSONField.from_db_value(context), scheduled
  for removal in Django 3.0. No project deprecation warnings in current tests.
- Actual browser OAuth and SMTP remain staging gates; local OAuth is mocked.
  Master, remote branches and production Coolify were not modified.
- Sources: https://docs.djangoproject.com/en/2.2/releases/2.2/ and
  https://docs.djangoproject.com/en/2.2/releases/2.2.28/; PyPI version metadata
  confirms Django 2.2.28 and sqlparse 0.4.4 require Python >=3.5.

## Next-stage instructions

After confirming the Django 2.2 merge, create upgrade/django-3.0 from migración
when authorized. Keep a baseline WSGI image from the integration commit before
editing. Read Django 3.0 release notes and verify its Python support window:
select and test an overlapping Python version while still on Django 2.2 before
the framework jump. Update social-auth to remove JSONField.from_db_value(context)
and verify Google provider/UID continuity. Recheck Pillow/ReportLab wheels for
the new Python; avoid guessing compatible versions. Run fresh, --from-image and
private-backup checks. Django 2.2/Python 3.5 remain unsupported intermediate
runtimes; the full supported-version objective remains pending.
