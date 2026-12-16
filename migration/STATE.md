# Migration checkpoint

Status: Django 4.1 stage verified. Overall migration incomplete.
Base: migración 684dc6b. Integration: migración. Work: upgrade/django-4.1.
Validated runtime: Django 4.1.13 and Python 3.8.20.
Next target: Django 4.2.latest on upgrade/django-4.2.

Confirm the Django 4.1 merge in git when resuming. Start the next stage from
integration when the user asks to continue. Prior evidence is in migration/HISTORY.md.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. This historical November snapshot has
4 users and 3 Google associations. Keep actual data and credentials out of Git
and test output. Do not use the ignored checkout-root SQLite.

## Django 4.1 evidence

- Previous image verified as Django 4.0.10 and tagged
  acordemos-stage-baseline:django-4.0.10. Image ID
  sha256:0f3f875c39d4fe3a9cfbd820c386f32c3b673e78cb0e2ef4897670dec6cd68e2.
- Django was the only changed dependency. social-auth-app-django 5.4.2 and
  social-auth-core 4.5.4 still pass the simulated Google callback and existing
  account reuse tests. System checks, pip check and migration drift checks passed.
  No new application migrations required.
- 19 Django tests and 5 fingerprint tests passed. A targeted admin login test
  verifies a legacy masked CSRF cookie is accepted when HTTPS is forwarded by
  the proxy. Django 4.1 emits an unmasked CSRF cookie by default.
- Docker evidence in .migration-results:
  - Fresh install: acordemos-check-e10c3ef2eb44.
  - Upgrade from Django 4.0.10: acordemos-check-bab5e0393b46.
  - Private backup copy: acordemos-check-2003e8ebdafd.
- The historical SQLite rehearsal preserved the 4 users, 3 Google associations,
  password hashes, existing permissions and attachment. Data in the 31 protected
  tables and both media files (historical attachment and test probe) survived
  container recreation. The historical copy gained the 30 expected framework
  view permissions without new grants to users. The source digest matched.
- Sources: https://docs.djangoproject.com/en/4.1/releases/4.1/ and
  https://docs.djangoproject.com/en/4.1/releases/4.1.13/.

## Next-stage instructions

Verify and retain the Django 4.1 WSGI image before changing pins. Read the 4.2
release notes, review compatibility constraints and repeat the three Docker
rehearsals from PLAN.md. Retain the single Compose file and deployed volume.

Before Django 5.0, review the links that use GET to call Django LogoutView and
convert those forms to CSRF-protected POST while retaining the redirect behavior.
Remove deprecated USE_L10N while preserving localized display. Review the
python3-openid defusedxml warning when updating dependencies. Recheck compatible
social-auth packages as the Django/Python version window changes.

Django 4.1 is an intermediate runtime. Real Google OAuth, SMTP and a rehearsal
using a recent production snapshot are staging gates for the final cutover.
