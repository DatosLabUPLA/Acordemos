# Migration checkpoint

Status: Django 5.0 stage verified. Overall migration incomplete.
Base: migración bb5a8bd. Integration: migración. Work: upgrade/django-5.0.
Validated runtime: Django 5.0.14 and Python 3.11.18.
Next target: Django 5.1.latest on upgrade/django-5.1.

Confirm the Django 5.0 merge in git when resuming. Start the next stage from
integration when the user asks to continue. Earlier evidence is in
migration/HISTORY.md.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. This historical snapshot has 4 users
and 3 Google associations. Keep actual data and credentials out of Git and test
output. Do not use the ignored checkout-root SQLite.

## Django 5.0 evidence

- Baseline acordemos-stage-baseline:django-4.2.30-python-3.11.18 verified as
  Django 4.2.30 / Python 3.11.18 / SQLite 3.40.1. Image ID
  sha256:ca9ddb998de5b95021f956e7474e1c2a7fd40e8d8aad33a650027b92728d835d.
- Django 5.0.14 is the latest patch in the 5.0 series. The existing Python
  image and the other dependencies pass pip check and the Docker suite.
  social-auth-app-django 5.4.3 / social-auth-core 4.9.1 still pass the simulated
  Google callback and existing-account reuse.
- Both logout paths use Django LogoutView. The menu submits a CSRF-protected
  POST to /salir/ and redirects home. The added regression verifies both paths
  reject GET and a POST without CSRF without ending the session, then end the
  session on a valid POST. Removed USE_L10N, which was already set to True.
- 20 Django tests and 5 fingerprint tests passed. No new application
  migrations were required. The backup contains PBKDF2 and unusable password
  markers only, with no hashes requiring the removed CryptPasswordHasher.
- Docker evidence in .migration-results:
  - Fresh install: acordemos-check-fe03b6456849.
  - Upgrade from Django 4.2.30: acordemos-check-751acb8b569f.
  - Private backup copy: acordemos-check-0ca315540691.
- The historical SQLite copy preserved 4 users, 3 Google associations,
  password hashes, permissions and the historical attachment. Verified all
  31 protected tables and media through recreation. The source digest matched.
  The old copy gained the 30 expected framework view permissions without
  assigning new grants to users.
- Sources: https://docs.djangoproject.com/en/5.0/releases/5.0/,
  https://docs.djangoproject.com/en/5.0/releases/5.0.14/, and
  https://pypi.org/pypi/Django/5.0.14/json.

## Next-stage instructions

Retain the Django 5.0 WSGI image before upgrading. Review Django 5.1 release
notes, Python support and social-auth version constraints. Repeat the three
Docker rehearsals from PLAN.md and preserve the Compose and volume identity.

Django 5.0 is an intermediate, unsupported runtime. Real browser Google OAuth,
SMTP and a rehearsal using a recent production snapshot remain staging gates.
