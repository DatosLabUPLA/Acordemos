# Executable migration plan for agents

## Objective and branch protocol

Starting point: master at c89f278, Django 1.11.7, Python 3.5.10. Production is
Coolify with one compose.yaml, Gunicorn/Nginx and resource-owned acordemos-data.
SQLite is /data/GestorAcuerdos.sqlite3; media is /data/media. Imported files are
promoted only when the active database does not exist. Never replace active data
with the historical SQLite still present as an ignored file in the checkout.

Integration branch: `migración`. Stage branches: `upgrade/django-X.Y` created
from current integration HEAD. First stage upgrades to 1.11.29, leaving Python
and unrelated dependencies stable. Run the gates below, commit stage results,
switch to migración and merge --no-ff. Record the resulting merge in git history.
The next stage always starts from integration, never from master or an old stage.

Route: 1.11.latest -> 2.0.latest -> 2.1.latest -> 2.2.latest -> 3.0.latest ->
3.1.latest -> 3.2.latest -> 4.0.latest -> 4.1.latest -> 4.2.latest -> 5.0.latest ->
5.1.latest -> 5.2.latest -> 6.0.latest -> 6.1.latest. Recheck current releases when
resuming. 6.1 was the latest stable series consulted on 2026-12-15. Choose the
latest Python supported by all runtime dependencies at the end. Use overlapping
Python support windows at earlier steps. Unsupported intermediate releases are
temporary local compatibility steps. Recheck every dependency compatibility
before each stage, particularly social-auth, Pillow, ReportLab and Gunicorn.

Final promotion: master is currently the deployed/default branch; main does not
exist initially. Prepare a PR/promotion procedure into main from the validated
integration branch, preserving history and documenting the default-branch and
Coolify branch change. Never change live deployment settings as part of a local
stage. Do not label the overall migration complete after the 1.11 stage.

## Stage gates

1. Read official release/deprecation notes. Pin exact versions and test runtime
   compatibility. Fix deprecated project APIs before the release that removes
   them. Record third-party warnings separately from application warnings.
2. Run scripts/verify_migration.py. It builds the production images, checks
   migrations, runs functional tests, imports a database, serves HTTP through
   Nginx and recreates the containers with the same disposable named volume.
   Before changing dependencies, keep a WSGI image built from integration HEAD.
   Pass --from-image <previous-stage-image> for an additional synthetic database
   rehearsal created by the preceding Django version, exercising built-in auth
   migrations that may already be applied in the historical private backup.
3. Run the same command with --database pointing at a private consistent backup.
   Retain the backup outside the checkout. Do not store real fixtures in Git.
   Preserve data hashes and IDs, password hashes, groups, permissions, Google
   provider/UID associations and attached media. For deliberate transformations,
   add an explicit data migration and targeted invariant test; do not disable
   verification just to get a pass. Preserve old migration files.
   Since Django 2.1 the verifier permits only newly generated view permissions
   for installed models declaring that default permission. It hashes all old
   permission rows by ID, keeps content types and all grants strict, and requires
   complete view-permission coverage. Since Django 4.0 it compares the two
   social-auth JSON payload columns by decoded content during upgrade so the
   JSONField conversion can change serialization while preserving all values.
   The framework may add association timestamps, and existing timestamps must
   be preserved. The social-auth identifier backfill may also label the
   existing Google UIDs as email, while preserving the UIDs and their owners.
   After migrate, verify that the stored JSON, identifier keys, new permission rows and all
   other protected data remain identical through container recreation.
4. Document fresh-install and restored-database results, expected schema changes,
   warnings and tests still requiring credentials. Google HTTP responses are
   mocked in local/CI tests; actual browser OAuth/SMTP are separate staging gates.
5. Only merge after local gates pass. Record problems with business behavior
   discovered by baseline tests and fix only concrete regressions/blockers needed
   for a truthful gate. Keep each change reviewable.

## Data and final cutover

Git carries code and schema/data migration files; Coolify retains its live
volume. Each test must use a copy and a distinct project/volume. Four users in
the November backup are historical evidence, never the required production count.

Before final release, rehearse the entire old-to-new path against a recent
consistent production snapshot. Prove whether the final migration graph can run
directly from legacy SQLite; otherwise publish the required intermediate image
tags/steps. Never assume forward migration implies old-code compatibility.

Required final implementation: an explicit single-run upgrade operation runnable
from Coolify that validates the database, takes an engine-consistent backup,
records current schema/version, runs the reviewed migration plan and validates
data invariants. It must refuse concurrent upgrades and incomplete imports, fail
closed and retain recovery information. Test interruption and retry. Keep initial
import distinct from upgrades; ordinary web worker startup must not run schema
migrations concurrently. Migration management scripts run with the application
UID to preserve data ownership.

Cutover: maintenance on, quiesce current requests/writers, back up SQLite using
SQLite backup support plus media, run the rehearsed upgrade once, start new
image on existing volume, verify data/Google login/uploads/PDF and a controlled
write, maintenance off. A maintenance page alone is not a database backup or
a guarantee every background writer has stopped. Rollback restores the matching
image and pre-upgrade data/media snapshot, with maintenance kept on until checked.
Do not replace a running SQLite file through Files. Downloading only the main
file while WAL/writers are active is not a consistent backup method.

## Security maintenance deliverables

Keep a CI gate for every stage/PR using synthetic data. Add tested dependency
update proposals and dependency/image vulnerability checks when the runtime is
supported. Do not auto-merge incompatible/security upgrades on obsolete Python.
At final promotion deliver a version/support inventory, patch update procedure,
backup/restore procedure and next supported-series route. Pin production runtime
images/dependencies to reproducible versions with a documented update mechanism.

## Sources

- https://docs.djangoproject.com/en/dev/howto/upgrade-version/
- https://www.djangoproject.com/download/
- https://docs.djangoproject.com/en/1.11/releases/1.11.29/
