# Migration checkpoint

Status: Django 4.0 stage verified. Overall migration incomplete.
Base: migración adc596f. Integration: migración. Work: upgrade/django-4.0.
Validated runtime: Django 4.0.10 and Python 3.8.20.
Next target: Django 4.1.latest on upgrade/django-4.1.

Confirm the Django 4.0 merge with git log when resuming. Start the next stage
from integration when the user asks to continue. Prior evidence is in
migration/HISTORY.md.

Private backup: %LOCALAPPDATA%/DatosLab/Acordemos/20261114-213136/backup/
GestorAcuerdos.sqlite3, with media sibling. This historical November snapshot has
4 users and 3 Google associations. Do not use the ignored checkout-root SQLite.
Keep actual data and credentials out of Git and test output.

## Django 4.0 evidence

- Previous image verified as Django 3.2.25 and tagged
  acordemos-stage-baseline:django-3.2.25. Image ID
  sha256:db9c1fa348c829284abeae8dec82aea1013dd8305594b8e968a29b60f41c0f9f.
- Pinned social-auth-app-django 5.4.2 and social-auth-core 4.5.4 based on their
  published Django and Python constraints. Updated their pinned HTTP and JWT
  dependencies. Removed the legacy GoogleOpenId backend that no longer exists
  in social-core. The Google OAuth2 route and historical email UID are preserved.
- 18 Django tests and 5 fingerprint tests passed, alongside system checks,
  migration drift checks and pip check. Google tests mock external calls and
  verify the exact callback, token exchange, session and existing account reuse.
- Docker run IDs in .migration-results:
  - Fresh install: acordemos-check-d90833d8baf5.
  - Update from Django 3.2.25: acordemos-check-b634482ff849.
  - Read-only private backup copy: acordemos-check-7f1ab92ed858.
- The old image rehearsal included a linked Google identity with nested
  synthetic OAuth metadata. Upstream social_django migrations 0009–0016 add
  timestamps, update keys/indexes and convert the social-auth JSON fields.
  The verifier checked unchanged identities and decoded JSON. It allows only
  known new timestamps during the upgrade and checks stored values exactly
  across subsequent container recreation.
- The private rehearsal preserved all 4 users, 3 Google associations, legacy
  password hashes, permissions and the historical attachment. The 31 protected
  tables passed verification, with 30 expected view permissions added without
  granting them to users, and the source digest remained unchanged.
- Production OAuth and SMTP still require staging verification. Old pre-3.1
  session encodings are removed in Django 4.0. Plan for users with those old
  sessions to sign in again after final cutover.
- Sources: https://docs.djangoproject.com/en/4.0/releases/4.0/ and
  https://docs.djangoproject.com/en/4.0/releases/4.0.10/.
  Package metadata: https://pypi.org/pypi/social-auth-app-django/5.4.2/json
  and https://pypi.org/pypi/social-auth-core/4.5.4/json.

## Next-stage instructions

Preserve the validated Django 4.0 WSGI image before editing, then check Django
4.1 release notes and dependency constraints. Repeat the fresh, previous-image
and private-backup gates from PLAN.md. Keep the single Compose file and the
deployed volume identity.

Address USE_L10N before Django 5.0 and review python3-openid's defusedxml
deprecation when moving Python or dependencies. Recheck social-auth releases
as each supported Django/Python window opens. This is an intermediate runtime.
Rehearse final cutover with a recent production snapshot in staging.
