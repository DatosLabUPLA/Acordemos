# Migration checkpoint

Status: Django 4.2 stage verified. Overall migration incomplete.
Base: migración f0a2d5d. Integration: migración. Work: upgrade/django-4.2.
Validated runtime: Django 4.2.30 and Python 3.11.18.
Next target: Django 5.0.latest on upgrade/django-5.0.

Confirm the Django 4.2 merge in git when resuming. Start the next stage from
integration when the user asks to continue. Earlier evidence is in
migration/HISTORY.md.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. This historical snapshot has 4 users
and 3 Google associations. Keep actual data and credentials out of Git and test
output. Do not use the ignored checkout-root SQLite.

## Django 4.2 evidence

- Baseline image acordemos-stage-baseline:django-4.1.13-python-3.11.18
  verified as Django 4.1.13 / Python 3.11.18 / SQLite 3.40.1. Image ID
  sha256:5aa0efd80917a419ce941c46f0cebe986788a10dd3a91836b105fc91d416e2b5.
- Django 4.2.30 is the latest patch on the 4.2 series. Python 3.11 is supported
  and SQLite 3.40.1 meets the 3.21.0 minimum. Kept the existing Python
  image and other dependency pins. pip check verified all installed
  requirements, including Django's asgiref and sqlparse constraints.
- 19 Django tests and 5 fingerprint tests passed with production images.
  The functional suite covers simulated Google OAuth and linked account reuse,
  password login, admin permissions, workflows, uploads, PDF and local mail.
  Django checks and migration drift checks passed. No new application
  migrations were required.
- Docker evidence in .migration-results:
  - Fresh install: acordemos-check-0d88066c164b.
  - Upgrade from Django 4.1.13: acordemos-check-5d003490487b.
  - Private backup copy: acordemos-check-295e5ca770ed.
- The copied historical SQLite preserved all 4 users, 3 Google associations,
  password hashes, permissions and the historical attachment. The source
  digest matched. Verified the 31 protected tables and media after container
  recreation. The old copy gained the 30 expected framework view permissions
  without assigning them to users.
- Sources: https://docs.djangoproject.com/en/4.2/releases/4.2/,
  https://docs.djangoproject.com/en/4.2/releases/4.2.30/, and
  https://pypi.org/pypi/Django/4.2.30/json.

## Next-stage instructions

Retain the Django 4.2 WSGI image, verify the Django 5.0 requirements and repeat
all three Docker rehearsals in PLAN.md. Keep the single Compose file and the
volume identity.

Django 5.0 removes GET support from LogoutView and the USE_L10N setting. Review
all callers of the logout routes, implement CSRF-protected POST while preserving
the redirect, and verify navigation and logout in Docker. Remove USE_L10N while
preserving the localized display. Review third-party deprecations and ensure
historical migrations remain loadable.

Django 4.2 is an intermediate, unsupported runtime. Real browser Google OAuth,
SMTP and a rehearsal using a recent production snapshot remain staging gates.
