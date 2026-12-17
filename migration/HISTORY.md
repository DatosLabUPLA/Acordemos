# Completed migration stage evidence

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

## Django 3.1 evidence recorded 2026-12-15

- Created upgrade/django-3.1 from integration a2e2cc2. Preserved baseline
  acordemos-stage-baseline:django-3.0.14, verified version 3.0.14,
  image sha256:dc4da10bfdf2b24c117b95f2d32f961199a5b45653aa51e8e85e97fad424dfbf.
- Django 3.1.14 / Python 3.8.20. Other dependency pins retained and pip check
  passes. No application schema changes or new application migrations needed.
- 18 Django tests and 4 fingerprint tests pass. New validation test accepts
  150-character User.first_name and rejects 151 characters. Existing OAuth,
  password login, readonly/edit admin permissions, workflow, PDF, email and
  upload tests pass.
- Project URL patterns now use django.urls.re_path/include. Expressions,
  route names and string-valued captured parameters are preserved. No remaining
  django.conf.urls.url calls in project Python. External social_django URL
  deprecations remain a dependency upgrade item before Django 4.
- Genuine 3.0.14 -> 3.1.14 rehearsal passed at
  .migration-results/acordemos-check-7da4f0766aa7, exercising
  auth.0012_alter_user_first_name_max_length. Existing user/group/direct/group
  permission values, IDs and hashes preserved. Synthetic legacy password and
  permission-resolution checks passed; no view grants were added to users.
- Private legacy SQLite/media rehearsal passed at
  .migration-results/acordemos-check-0460d00f5550. All original values/counts of
  31 protected tables, 4 users and Google associations preserved. Only 30 missing
  framework view permissions added. Integrity/foreign keys/source digest passed;
  database and attachments survived container recreation.
- Final fresh-install rehearsal passed at
  .migration-results/acordemos-check-66bdad0a2577. All three final rehearsals
  passed the functional/schema/import/HTTP/container-recreation gates.
- Followed Django 3.1 SHA-256 signing/session defaults; no SHA-1 compatibility
  override introduced. Old session formats are transitional framework behavior,
  not persistent business data. Final cutover must avoid mixed-version writers.
- Remaining warnings are third-party collections aliases, defusedxml.cElementTree,
  social-auth urlquote and social_django URLs. Address before Python 3.10/Django 4.
- Temporary test resources cleaned up after each run. Master, production Coolify
  and remote branches unchanged. Browser OAuth and SMTP remain staging gates.
- Sources: https://docs.djangoproject.com/en/3.1/releases/3.1/ and
  https://docs.djangoproject.com/en/3.1/releases/3.1.14/.

- Integrated into migración in merge 9dd2a8d.

## Django 3.2 evidence recorded 2026-12-16

- Baseline image acordemos-stage-baseline:django-3.1.14 was checked with
  python -m django --version. Image ID
  sha256:1cd154d6f732e0c83df74400f4018e99955a0727afaa3b0df2d8c1189c7daaa4.
- Django 3.2 automatically discovers the existing AppConfig. Its old name
  pointed at the project package. The app now declares Apps.Acordemos as its
  full module path and keeps the Acordemos app label. DEFAULT_AUTO_FIELD is
  explicitly AutoField to preserve the implicit primary key type.
- All three local Docker rehearsals passed Django checks, migration drift
  checks, pip check, 18 Django tests and 4 fingerprint tests. No new app
  migrations or app schema changes were required.
- Test logs under .migration-results:
  - Fresh install: acordemos-check-f1979b95eeca.
  - Upgrade from the Django 3.1.14 image: acordemos-check-1b3eeb7b3d85.
  - Historical private SQLite/media copy: acordemos-check-a1d26ba120cd.
- In the private rehearsal, the verifier preserved original values in all 31
  protected tables, 4 users, password hashes, permissions, Google associations
  and the historical attachment. It allowed 30 missing framework view
  permissions to be added, with no grants to existing users. The source digest
  matched and the data and media passed validation after container recreation.
- Source: https://docs.djangoproject.com/en/3.2/releases/3.2/ and
  https://docs.djangoproject.com/en/3.2/releases/3.2.25/.

- Integrated into migración in merge adc596f.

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

- Integrated into migración in merge 684dc6b.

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

- Integrated into migración in merge 4cae070.

## Python 3.11 and dependency evidence

- Python 3.11 is the highest Django 4.1 supports; pinned 3.11.18 on the
  existing slim Bookworm base. Gunicorn 27.0.1 and pip 26.3.1 are pinned in
  Dockerfile. The CI host Python runs the verifier; the app runs in Docker.
- Kept Django 4.1.13 and refreshed compatible requirements including Pillow
  13.0.0, ReportLab 5.1.3 and the HTTP/crypto/SQL stack. Pinned Django's
  asgiref dependency. defusedxml, python3-openid and requests-oauthlib remained
  at their available compatible releases.
- social-auth-app-django 5.4.3 accepts Django 4.1 and requires social-auth-core
  ~=4.4, so pinned core 4.9.1. The next app series requires a newer Django.
  The Google callback and legacy account reuse pass with mocked Google.
- Passed system checks, migration drift check, pip check, 19 Django tests,
  5 fingerprint tests, and an in-image JPEG/PNG write/read smoke check.
  The previous-stage database required no schema migrations.
- Docker evidence in .migration-results:
  - Fresh install: acordemos-check-d3ff099d71b2.
  - Upgrade from Django 4.1.13 / Python 3.8.20: acordemos-check-b92d424e6462.
  - Private backup copy: acordemos-check-be72bf6582ce.
- Old image: acordemos-stage-baseline:django-4.1.13-python-3.8.20, ID
  sha256:30c587435e2b2f8299c6c695f93966ff033ed1217eabdc5766c73deea4ac426e.
- The historical SQLite copy preserved all 4 users, 3 Google associations,
  password hashes, permissions and the historical attachment. The verifier
  checked 31 protected tables and persisted data and media after recreation.
  The source digest matched and only 30 expected framework view permissions
  were added to the copy, with no grants to users.
- Sources: https://docs.djangoproject.com/en/4.1/releases/4.1/,
  https://www.python.org/downloads/release/python-31118/,
  https://pypi.org/pypi/social-auth-app-django/5.4.3/json,
  https://pypi.org/pypi/social-auth-core/4.9.1/json.

- Integrated into migración in merge f0a2d5d.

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

- Integrated into migración in merge bb5a8bd.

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

- Integrated into migración in merge 3c6f6c3.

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

- Integrated into migración in merge a46615c.

## Django 5.2 and Python 3.14 evidence

- Baseline acordemos-stage-baseline:django-5.1.15-python-3.11.18 verified as
  Django 5.1.15 / Python 3.11.18 / SQLite 3.40.1. Image ID
  sha256:c537f415ebfdd33e6d7320ad1d78f344c488bd38b4438236d3d38b45723ad899.
- Pinned Django 5.2.20 and Python 3.14.11, the latest patch of the highest
  Python series supported by Django 5.2. Kept slim Bookworm. The installed
  runtime uses SQLite 3.40.1. Verified the existing compatible pins and updated
  social-auth-app-django to 8.3.0 and social-auth-core to 7.4.0. pip check
  passed. Gunicorn, Pillow and ReportLab continued to work. An in-image
  JPEG/PNG round trip passed.
- The Google sign-in form now submits a CSRF-protected POST. The public
  callback remains /auth/google/callback. Userinfo uses the upstream Google
  backend so it requires a verified email. The snapshot has three email UIDs
  and no saved Google subjects, so the current and historical identifier key
  is explicitly email to preserve those links. No unverified legacy UID
  migration override was enabled. The mocked flow still reuses a linked user.
- The upstream social_django migrations 0017–0022 run on the prior image DB
  and the historical backup. The verifier permits adding the correct
  identifier-key metadata and still checks existing UIDs, owners and metadata,
  plus exact stored state after container recreation. It runs shell at
  verbosity 0 to avoid mixing auto-import diagnostics with JSON.
- All three rehearsals passed 21 Django tests, 6 fingerprint tests, system
  checks, migration drift checks, pip check and HTTP checks.
  - Fresh install: acordemos-check-1bb69e1a9f97.
  - Upgrade from Django 5.1.15 and Python 3.11.18: acordemos-check-21329fc169ec.
  - Private backup copy: acordemos-check-ed299c5b5509.
- Verified 31 protected tables and media through recreation. The historical
  SQLite copy preserved 4 users, 3 Google associations, password hashes,
  permissions and the historical attachment. The source digest matched.
  The old copy gained 30 expected framework view permissions without grants
  to existing users.
- Sources: https://docs.djangoproject.com/en/5.2/releases/5.2/,
  https://docs.djangoproject.com/en/5.2/releases/5.2.20/,
  https://www.python.org/downloads/release/python-31411/, and
  https://python-social-auth.readthedocs.io/en/latest/configuration/django.html.

- Integrated into migración in merge 5d83623.

## Django 6.0 evidence

- Baseline acordemos-stage-baseline:django-5.2.20-python-3.14.11 verified as
  Django 5.2.20 / Python 3.14.11 / SQLite 3.40.1. Image ID
  sha256:1092777bfa3e422adc9e4c13bf75a0e26c514d50370c655a4e20689ed6664f2d.
- Pinned Django 6.0.11. Python 3.14.11 and SQLite 3.40.1 are compatible.
  Existing asgiref, sqlparse and other dependencies passed pip check. Kept
  the explicit AutoField setting to preserve the original primary key type
  across Django 6.0's default change. No application changes or new app
  migrations were required.
- 21 Django tests and 6 fingerprint tests passed. The suite covers simulated
  Google OAuth, linked account reuse, CSRF-protected login and logout, admin
  permissions, workflows, file uploads, PDF generation and local email.
- Docker evidence in .migration-results:
  - Fresh install: acordemos-check-ff2cea60808d.
  - Upgrade from Django 5.2.20: acordemos-check-3313e4b95b49.
  - Private backup copy: acordemos-check-f48f34750bc9.
- The historical SQLite copy preserved 4 users, 3 Google associations,
  password hashes, permissions and the historical attachment. Verified the 31
  protected tables, Google identifier keys and media after container recreation.
  The source digest matched. Only 30 expected framework view permissions were
  added to the old copy, with no new grants to users.
- Sources: https://docs.djangoproject.com/en/6.0/releases/6.0/,
  https://docs.djangoproject.com/en/6.0/releases/6.0.11/, and
  https://pypi.org/pypi/Django/6.0.11/json.

- Integrated into migración in merge c744a97.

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

- Integrated into migración in merge 8be282e.
