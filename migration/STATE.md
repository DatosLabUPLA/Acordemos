# Migration checkpoint

Status: Django 3.0 stage complete. Overall migration incomplete.
Base: migración bd3cae8. Integration: migración. Work: upgrade/django-3.0.
Target for this stage: Django 3.0.14, Python 3.8.20. Python bridge validated on Django 2.2.
Next target after successful merge: Django 3.1.latest on upgrade/django-3.1.

Integration protocol for this checkpoint: commit on upgrade/django-3.0 and
merge --no-ff into migración. Confirm the resulting merge with git log before
continuing. Next task when requested: create upgrade/django-3.1 from migración.
Do not repeat completed checks unless source changes or a new failure warrants it.

Private backup available locally under %LOCALAPPDATA%/DatosLab/Acordemos/
20261114-213136/backup/GestorAcuerdos.sqlite3, with media sibling. It contains
4 users and legacy application data. The ignored checkout-root SQLite has one
user and empty application tables. The backup is a November snapshot and is
not asserted to represent current production. Do not print user identities.

Prior-stage evidence is in migration/HISTORY.md. Read it only when investigating
a regression or reconstructing a previous baseline.

## Django 3.0 evidence recorded 2026-12-15

- Created upgrade/django-3.0 from integration bd3cae8. Kept prior image
  acordemos-stage-baseline:django-2.2.28 (Django 2.2.28/Python 3.5.10),
  sha256:13e2105c41bd133a9d9f3e9c8eb2f1446fe83203f47e7bc5f2f7042f3ffc3a50.
- Python 3.8.20 slim-bookworm is an overlap supported by Django 2.2 and 3.0.
  pip upgraded to 24.3.1 for this interpreter. Pillow 7.2.0 and ReportLab 3.5.68
  install compatible wheels and pass upload/PDF tests. Gunicorn stays 20.1.0.
- social-auth-app-django 3.1.0 removes the old JSONField.from_db_value(context)
  signature and preserves the existing migration graph and Google email UID
  association. social-auth-core stays 1.7.0 for this incremental step.
- Initial Python bridge exposed defusedxml 0.5.0 ElementTree incompatibility.
  Upgraded defusedxml to 0.7.1 and python3-openid to 3.2.0, with pip constraints
  and tests passing. Do not revert these pins on Python 3.8.
- Complete Python bridge (Django 2.2.28/Python 3.8.20 from old Python 3.5 image)
  passed at .migration-results/acordemos-check-170efdcc2461. Retained image
  acordemos-stage-baseline:django-2.2.28-python3.8. Anonymous HTTPS GET to Google
  userinfo succeeded at TLS and returned expected HTTP 401 without credentials.
- Django 3.0.14 stage-to-stage upgrade passed at
  .migration-results/acordemos-check-ea6062c0f490. Verifier now also checks the
  legacy synthetic user's password using check_password without a setter,
  direct/group permission resolution, and absence of automatic view grants.
  It does not rewrite that user's password hash as part of verification.
- Private legacy SQLite/media rehearsal passed at
  .migration-results/acordemos-check-b7bca4bdcc68. Original 4 users and all values
  in 31 protected tables preserved, including Google associations and grants.
  Only the 30 missing framework view permissions were added. SQLite integrity,
  foreign keys, source digest, media and container-recreation checks passed.
- 17 Django tests and 4 fingerprint tests pass. System/model migration checks
  and pip check pass. No application model changes or migrations needed.
  Final fresh-install rehearsal passed at
  .migration-results/acordemos-check-8cfb311d2c91, including synthetic password
  verification and direct/group permission resolution after migration.
- Temporary test projects/volumes cleaned up by runner. Production Coolify,
  master and remote branches were not modified. Browser OAuth/SMTP remain
  staging gates; local OAuth HTTP calls are mocked.
- Reviewed official Django 3.0/3.0.14 release notes and PyPI distributions for
  compatible pins. Overall upgrade remains incomplete and current runtimes are
  unsupported. Keep this as a local compatibility checkpoint.

## Next-stage instructions

After confirming the Django 3.0 merge, create upgrade/django-3.1 from migración
when authorized. Keep a baseline WSGI image before editing. Read the 3.1 release
notes and run fresh, --from-image and private-backup gates. Python 3.8.20 is
already validated; select a newer interpreter only with an explicit overlapping
compatibility rehearsal. Review Django built-in auth schema migrations and
prove existing user names/password hashes/permissions remain intact.

Remaining third-party warnings must be addressed before Python 3.10/Django 4:
pytz/urllib3/social-core use collections aliases, python3-openid probes deprecated
defusedxml.cElementTree, and social-auth uses django.utils.http.urlquote.
Django 3.0 and Python 3.8 remain unsupported intermediate runtimes. The complete
supported-version objective, real staging OAuth/SMTP and final cutover automation
remain pending.
