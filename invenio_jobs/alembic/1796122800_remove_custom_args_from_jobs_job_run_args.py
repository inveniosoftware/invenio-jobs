# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Remove custom_args from jobs_job.run_args."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql
from sqlalchemy_utils.types import JSONType, UUIDType

# revision identifiers, used by Alembic.
revision = "1796122800"
down_revision = "1784553083"
branch_labels = ()
depends_on = None


JSON = (
    sa.JSON()
    .with_variant(postgresql.JSONB(none_as_null=True), "postgresql")
    .with_variant(JSONType(), "sqlite")
    .with_variant(JSONType(), "mysql")
)

jobs_job = sa.table(
    "jobs_job",
    sa.column("id", UUIDType),
    sa.column("run_args", JSON),
)


def upgrade():
    """Upgrade database."""
    # The "custom args" feature allowed administrators to inject arbitrary
    # keyword arguments into any registered Celery task. It has been removed,
    # so drop the stored values to avoid passing unexpected arguments to tasks.
    conn = op.get_bind()
    rows = conn.execute(sa.select(jobs_job.c.id, jobs_job.c.run_args)).fetchall()
    for job_id, run_args in rows:
        if not isinstance(run_args, dict) or "custom_args" not in run_args:
            continue
        cleaned = {k: v for k, v in run_args.items() if k != "custom_args"}
        conn.execute(
            jobs_job.update().where(jobs_job.c.id == job_id).values(run_args=cleaned)
        )


def downgrade():
    """Downgrade database."""
    # Removed data cannot be restored.
    pass
