# Migration checkpoint

Status: Django 3.1 stage complete; merge into migración after committing this checkpoint. Overall migration incomplete.
Base: migración a2e2cc2. Integration: migración. Work: upgrade/django-3.1.
Target for this stage: Django 3.1.14, Python 3.8.20.
Next target after successful merge: Django 3.2.latest on upgrade/django-3.2.

Integration protocol for this checkpoint: commit on upgrade/django-3.1 and
merge --no-ff into migración. Confirm the resulting merge with git log before
continuing. Next task when requested: create upgrade/django-3.2 from migración.
Do not repeat completed checks unless source changes or a new failure warrants it.

Private backup available locally under %LOCALAPPDATA%/DatosLab/Acordemos/
20261114-213136/backup/GestorAcuerdos.sqlite3, with media sibling. It contains
4 users and legacy application data. The ignored checkout-root SQLite has one
user and empty application tables. The backup is a November snapshot and is
not asserted to represent current production. Do not print user identities.

Prior-stage evidence is in migration/HISTORY.md. Read it only when investigating
a regression or reconstructing a previous baseline.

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

## Next-stage instructions

After confirming the Django 3.1 merge, create upgrade/django-3.2 from migración
when authorized. Keep the validated WSGI image before editing. Read the 3.2
release notes, review default auto-field choices and preserve existing primary
key types/values. Run fresh, --from-image and private-backup checks. Keep the
single compose.yaml and existing volume identity.

Before Django 4/Python 3.10, update third-party dependencies still using
collections aliases, defusedxml.cElementTree, django.utils.http.urlquote and
django.conf.urls.url. Project routes now use re_path and retain regex/string
parameter behavior. Django 3.1's signature/session defaults use SHA-256; no
legacy SHA-1 override was added. Final deployment should quiesce writers rather
than mix old and new workers on the live SQLite file.

Django 3.1 and Python 3.8 remain unsupported intermediate runtimes. The supported
runtime objective, real staging OAuth/SMTP and final cutover automation remain
pending. Prior stage evidence is archived in HISTORY.md.
