# Migration agent entry point

Read `migration/STATE.md` first, then `migration/PLAN.md`. These files are the
durable task state. Update them before stopping or merging a stage.

User objective: migrate the complete application to the newest stable Django
and newest compatible supported Python/dependencies, preserving live SQLite
data, Google associations, permissions and media. Complete one feature-release
stage at a time. The current authorization is to finish the Django 2.2 stage
and merge it into `migración`. Subsequent stages require the user to continue.

Use Context7 before new library/API work and official release notes for version
compatibility. Use Docker locally. Execute `python scripts/verify_migration.py`
for repeatable isolated checks. Use `--database <private-backup>` to rehearse
against a read-only backup. Real data and secrets must stay out of Git, CI and
test output. Never use production volumes for tests.

Branch names and promotion gates are in PLAN.md. The integration branch has an
accent: `migración`. Merge successful stages with --no-ff. Retain stage branches.
Keep deployment changes in the single compose.yaml. Preserve the Coolify
resource and named volume identity when eventually deploying modern code.
Avoid pushing branches, changing Coolify, or changing the default branch unless
the user authorizes those remote actions. Local commits/merges are authorized.

Efficiency: read STATE.md and git status/log before scanning broadly. Use the
verification runner logs for failures and report summaries. Cache Docker layers.
Do not repeat successful checks without a new change or unresolved failure.
Keep STATE.md focused on the current stage and next action. Archive completed
older evidence in migration/HISTORY.md and read it only when relevant.
