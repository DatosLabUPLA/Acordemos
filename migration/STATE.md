# Migration checkpoint

Status: Django 2.1 stage complete. Overall migration incomplete.
Base: migración 4136886. Integration: migración. Work: upgrade/django-2.1.
Target for this stage: Django 2.1.15, Python 3.5.10.
Next target after successful merge: Django 2.2.latest on upgrade/django-2.2.

Integration protocol for this checkpoint: commit on upgrade/django-2.1 and
merge --no-ff into migración. Confirm the resulting merge with git log before
continuing. Next task when requested: create upgrade/django-2.2 from migración.
Do not repeat completed checks unless source changes or a new failure warrants it.

Private backup available locally under %LOCALAPPDATA%/DatosLab/Acordemos/
20261114-213136/backup/GestorAcuerdos.sqlite3, with media sibling. It contains
4 users and legacy application data. The ignored checkout-root SQLite has one
user and empty application tables. The backup is a November snapshot and is
not asserted to represent current production. Do not print user identities.

## Django 2.1 evidence recorded 2026-12-15

- Created upgrade/django-2.1 from integration merge 4136886. Preserved baseline
  WSGI image acordemos-stage-baseline:django-2.0.13 from the previous stage,
  image sha256:5ddb7fca8acbdcccd5f29e7811af332976591bf777a3bc29a8c82c36f1be49ca.
- Django 2.1.15 / Python 3.5.10. Existing social-auth-app-django 2.1.0 and
  social-auth-core 1.7.0 remain compatible under local regression tests.
  No new application schema migrations required. Run migrate explicitly even
  when the schema is unchanged: post_migrate creates model view permissions.
- 16 Django tests pass, including new read-only admin access and continued
  access using the existing change permission. Four fingerprint tests pass,
  including rejection of changed/deleted permission rows, unauthorized new
  permissions, changed content types, and automatic grants to existing users.
- Replaced load staticfiles with load static in 21 templates, preserving their
  content and line endings. Project staticfiles deprecation warnings resolved.
- Fingerprints now protect django_content_type as well as application/auth/
  social tables (31 tables). Only missing view permissions for installed models
  with view in default_permissions can be added during migrate. Existing IDs,
  permission row hashes and all direct/group grants remain strict; all expected
  view permissions must exist afterwards. Post-upgrade snapshots must remain
  exactly stable through recreation. This is a documented framework addition,
  not a blanket exemption for auth_permission changes.
- The synthetic legacy fixture now includes a group, a group-assigned change
  permission and a directly assigned change permission, so grant preservation is
  exercised on populated join tables as well as the private snapshot.
- Genuine 2.0.13 -> 2.1.15 rehearsal passed at
  .migration-results/acordemos-check-65d3a967bd1b. Exactly 30 valid view permissions
  added; original users, group memberships/grants and row hashes preserved.
- Private legacy SQLite/media rehearsal passed at
  .migration-results/acordemos-check-37b52c7c61b8. Original 4 users and all protected
  values preserved; exactly 30 valid view permissions added. SQLite integrity,
  foreign keys, source backup digest and media/persistence checks passed.
- Initial fresh-install Docker rehearsal passed at
  .migration-results/acordemos-check-a33fc352002c. Final fresh rerun passed at
  .migration-results/acordemos-check-7533d4c14488 with 16 Django tests and all
  four verifier tests; already-present view permissions stayed unchanged.
- pip check reports no broken requirements. All disposable test containers and
  volumes were removed by the runner after each successful rehearsal.
- Remaining third-party warning: social_django JSONField.from_db_value(context)
  deprecated for Django 3.0. No project warnings remain in current test output.
- Production Coolify, master and remote branches were not changed. Real Google
  OAuth/browser credentials and SMTP remain staging verification gates.
- Sources: https://docs.djangoproject.com/en/2.1/releases/2.1/
  and https://docs.djangoproject.com/en/2.1/releases/2.1.15/.

## Previous Django 2.0 evidence recorded 2026-12-15

- Created upgrade/django-2.0 from integration merge 4fd800e.
- Django 2.0.13, Python 3.5.10, social-auth-app-django 2.1.0 and
  social-auth-core 1.7.0. Verified official release notes and PyPI source archives
  for compatibility; pip check reports no broken requirements.
- Replaced removed login/logout functions with LoginView/LogoutView. The login
  template was absent, so added a minimal form extending the existing base.
  Password login preserves a local next destination; external next destinations
  and invalid passwords are tested. Standard logout redirects to home.
- Reunion.fechaEnvio now uses timezone.now. Migration 0012 records the Python
  callable default through SeparateDatabaseAndState with no database operations.
  Existing schema/values stay intact; new meetings have aware timestamps.
- 14 Django tests pass, including all previous workflows and Google association
  preservation. Two host-side fingerprint regression tests pass. No missing model
  migrations detected; Django system checks pass.
- Fresh Django 2.0 synthetic rehearsal passed at
  .migration-results/acordemos-check-a6b60c4e773e.
- Final private legacy SQLite/media rehearsal passed at
  .migration-results/acordemos-check-7aff30d11a23. All values/counts in 30 protected
  tables, 4 users, associations and media retained after migrations and container
  recreation. SQLite integrity/foreign keys pass; source file digest unchanged.
- Additional genuine 1.11.29 -> 2.0.13 rehearsal passed at
  .migration-results/acordemos-check-c8b5a3125cca using previous-stage image
  acordemos-check-f908af3993c2-django:latest. It exercised built-in auth.0009,
  which the private backup already had. Final rerun passed at
  .migration-results/acordemos-check-37e5a8fe27bc with all 14 Django tests and
  both host fingerprint tests; data and media survived container recreation.
- Data verification initially failed after table reconstruction. The old helper
  hashed SELECT * physical column order, so harmless column reorder changed the
  digest. Fixed comparison to select columns by sorted name; added regressions
  proving row/column reorder is accepted but changed values/deleted rows fail.
  Retained strict equality for actual stored values; no invariants bypassed.
- Runner supports --from-image for future stage-to-stage database checks and
  overwrites inherited Google/SMTP environment with synthetic test values.
- Remaining third-party warning: social_django JSONField.from_db_value(context)
  is deprecated for Django 3.0. Review social-auth compatibility before that jump.
- Real OAuth browser exchange and real SMTP remain staging checks. Production
  Coolify, master, and remote branches were not modified by this local stage.
- For deployment, migrate explicitly before serving the upgraded app on the
  retained volume. This stage does not implement the final cutover operation yet.

## Previous Django 1.11 evidence recorded 2026-12-15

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

## Previous follow-up before Django 2.0 (resolved by Django 2.0 stage)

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

## Next-stage instructions

After confirming the Django 2.1 merge, create upgrade/django-2.2 from migración
when authorized. Keep a baseline WSGI image from this commit before editing.
Read 2.2 release notes and compatible Python/social-auth versions. Run fresh,
--from-image and private-backup checks. Review any framework-created permission
rows explicitly and preserve existing permission IDs/assignments when adapting
invariants for a documented schema change. Never broadly disable fingerprint
checks to allow new framework metadata. Django 2.1/Python 3.5 are intermediate
unsupported runtimes; the overall supported-version objective remains pending.
