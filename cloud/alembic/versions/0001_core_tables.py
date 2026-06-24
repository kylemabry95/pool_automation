"""core tables for pool automation cloud

Revision ID: 0001_core_tables
"""

from alembic import op
import sqlalchemy as sa


revision = "0001_core_tables"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tenants",
        sa.Column("tenant_id", sa.String(), primary_key=True),
        sa.Column("name", sa.String(), nullable=False),
    )
    op.create_table(
        "pools",
        sa.Column("pool_id", sa.String(), primary_key=True),
        sa.Column("tenant_id", sa.String(), sa.ForeignKey("tenants.tenant_id"), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("timezone", sa.String(), nullable=False),
        sa.Column("online", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_table(
        "components",
        sa.Column("component_id", sa.String(), primary_key=True),
        sa.Column("pool_id", sa.String(), sa.ForeignKey("pools.pool_id"), nullable=False),
        sa.Column("category", sa.String(), nullable=False),
        sa.Column("display_name", sa.String(), nullable=False),
        sa.Column("operational_state", sa.String(), nullable=False),
    )
    op.create_table(
        "audit_records",
        sa.Column("audit_id", sa.String(), primary_key=True),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("pool_id", sa.String(), nullable=False),
        sa.Column("actor_id", sa.String(), nullable=False),
        sa.Column("action", sa.String(), nullable=False),
        sa.Column("outcome", sa.String(), nullable=False),
        sa.Column("occurred_at_utc", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "telemetry_events",
        sa.Column("event_id", sa.String(), primary_key=True),
        sa.Column("tenant_id", sa.String(), nullable=False),
        sa.Column("pool_id", sa.String(), nullable=False),
        sa.Column("event_type", sa.String(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("event_time_utc", sa.DateTime(timezone=True), nullable=False),
        sa.Column("dedupe_key", sa.String(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("telemetry_events")
    op.drop_table("audit_records")
    op.drop_table("components")
    op.drop_table("pools")
    op.drop_table("tenants")
