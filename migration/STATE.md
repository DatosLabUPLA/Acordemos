# Migration checkpoint

Status: Django 1.11 stage complete. Overall migration incomplete.
Base: master c89f278. Integration: migración. Work: upgrade/django-1.11.
Target for this stage: Django 1.11.29, Python 3.5.10.
Next target after successful merge: Django 2.0.latest on upgrade/django-2.0.

Integration protocol for this checkpoint: commit on upgrade/django-1.11 and
merge --no-ff into migración. Confirm the resulting merge with git log before
continuing. Next task when requested: create upgrade/django-2.0 from migración.
Do not repeat completed checks unless source changes or a new failure warrants it.

Private backup available locally under %LOCALAPPDATA%/DatosLab/Acordemos/
20261114-213136/backup/GestorAcuerdos.sqlite3, with media sibling. It contains
4 users and legacy application data. The ignored checkout-root SQLite has one
user and empty application tables. The backup is a November snapshot and is
not asserted to represent current production. Do not print user identities.

## Evidence recorded 2026-12-15

- Baseline Django 1.11.7: 11 functional/authentication tests passed after fixing
  the test's use of a FieldFile context manager unsupported by that version.
- Django 1.11.29 / Python 3.5.10: 12 tests passed. Coverage includes anonymous
  admin login, new/returning Google OAuth with mocked Google HTTP calls,
  password admin login/logout, related-data pages, meeting create/edit,
  guest/topic/link/attendance creation, agreement/comment/vote/status updates,
  PDF bytes, upload persistence and two recipients in the local mail outbox.
- check and makemigrations --check --dry-run passed; no schema/model changes.
- Full synthetic Docker rehearsal passed. Local evidence folder
  .migration-results/acordemos-check-f2ba6758191d (11 tests at that point).
- Final synthetic runner with 12 tests and media hashing also passed at
  .migration-results/acordemos-check-f908af3993c2.
- Full private-backup rehearsal passed with the final 12 tests. Evidence folder
  .migration-results/acordemos-check-b2f277625afe. All 30 pre-existing application,
  auth and social-auth table counts/row hashes preserved across migrate and
  container deletion/recreation. SQLite integrity and foreign keys passed.
  Four users preserved. Media preserved (one real file and one synthetic probe).
  Source backup SHA-256 unchanged. Database path returned HTTP 404, uploads HTTP
  200, home and admin login HTTP 200; absent database returned 503.
- Temporary project volumes/containers were removed by the runner. Production
  Coolify and master were not changed. Real credentials were not used.
- CI definition added; remote Actions execution pending push/PR.
  checkout v7.0.1 and setup-python v7.1.0 refs verified against official GitHub
  tag refs and pinned to commit SHA; checkout credential persistence disabled.

## Known follow-up before Django 2.0

- social-auth-app-django 2.0.0/social-auth-core 1.5.0 emit RemovedInDjango20Warning
  for core.urlresolvers, field.rel and callable is_authenticated. Select matching
  social-auth versions and verify legacy provider/UID mapping before the jump.
- Project urls.py uses function-based auth_views.login/logout removed later.
  Replace with compatible class-based views and regression-test redirects.
- Reunion.fechaEnvio defaults to naive datetime.now under USE_TZ. A create-meeting
  test exposes the warning. Review timezone semantics, introduce timezone.now
  with an explicit default-only migration and prove existing timestamps survive.
- Real browser OAuth and real SMTP after staging deployment remain manual gates.
  Existing application access-control behavior was not redesigned by this patch.
- Django 1.11 and Python 3.5 remain unsupported. Stage success is a compatibility
  checkpoint, not completion of security modernization.
