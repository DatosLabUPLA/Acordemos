# Migration checkpoint

Status: Django 6.1 stage verified. Planned Django version upgrades complete.
Production cutover and security maintenance deliverables remain open.
Base: migración c744a97. Integration: migración. Work: upgrade/django-6.1.
Validated runtime: Django 6.1.4 and Python 3.14.11.

Confirm the Django 6.1 merge in git when resuming. Earlier evidence is in
migration/HISTORY.md. Consult PLAN.md for promotion, rollback and data gates.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. This historical snapshot has 4 users
and 3 Google associations. Keep actual data and credentials out of Git and test
output. Do not use the ignored checkout-root SQLite.

## Django 6.1 evidence

- Baseline acordemos-stage-baseline:django-6.0.11-python-3.14.11 verified as
  Django 6.0.11 / Python 3.14.11 / SQLite 3.40.1. Image ID
  sha256:24e795364e697a8408f0291f0014a2134eadd0e2d2df3dd73818fbd018227daa.
- Pinned Django 6.1.4. The existing Python 3.14.11, SQLite 3.40.1 and pinned
  dependencies passed the Docker checks. Kept the WSGI image definition and
  social-auth versions. No new application schema migrations were required.
- 21 Django tests and 6 fingerprint tests passed. The suite covers simulated
  Google OAuth, linked accounts, local email, CSRF, admin, workflows, uploads
  and PDF generation. Django system checks, migration drift and pip check passed.
- Docker evidence in .migration-results:
  - Fresh install: acordemos-check-0862ef4d284b.
  - Upgrade from Django 6.0.11: acordemos-check-da3d952609b2.
  - Private backup copy: acordemos-check-0886faf24c54.
- The historical copy preserved 4 users, 3 Google associations, password hashes,
  permissions and the historical attachment. The verifier checked 31 protected
  tables and persistence through container recreation. The source digest
  matched. The copy gained 30 expected framework view permissions without
  granting them to users.
- Sources: https://docs.djangoproject.com/en/6.1/releases/6.1/,
  https://docs.djangoproject.com/en/6.1/releases/6.1.4/, and
  https://pypi.org/pypi/Django/6.1.4/json.

## Remaining work before final promotion

Retain the Django 6.1 WSGI image. The version stage kept Python 3.14.11 to
validate the Django upgrade. Django 6.1.4 also supports Python 3.15. Validate the
highest Python supported by the full dependency set separately for final
promotion, as specified in PLAN.md.

Rehearse a recent consistent database and media snapshot, validate actual
Google OAuth and SMTP in staging, and finish the one-time migration, rollback
and maintenance procedures from PLAN.md. Keep the existing volume identity.
Django 6.1 deprecates legacy email configuration in favor of MAILERS. The
existing backend passed local tests. Review that change for future upgrades.

Google email remains a mutable identifier retained for historical access.
Before changing to stable subjects, collect verified subject evidence or plan
an explicit re-linking workflow. Do not enable unverified matching.
