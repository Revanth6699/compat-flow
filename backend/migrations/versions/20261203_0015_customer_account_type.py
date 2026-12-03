"""Replace the paid-subscriber account label with customer access.

Revision ID: 20261203_0015
Revises: 20261125_0014
"""
from alembic import op
import sqlalchemy as sa

revision = "20261203_0015"
down_revision = "20261125_0014"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("SELECT set_config('app.is_platform_admin', 'true', true)")
    op.drop_constraint("ck_users_account_type", "users", type_="check")
    op.execute("UPDATE users SET account_type = 'customer' WHERE account_type = 'subscriber'")
    op.create_check_constraint(
        "ck_users_account_type",
        "users",
        "account_type IN ('demo', 'customer', 'enterprise')",
    )
    op.alter_column(
        "users",
        "account_type",
        existing_type=sa.String(length=20),
        server_default="customer",
    )


def downgrade() -> None:
    op.execute("SELECT set_config('app.is_platform_admin', 'true', true)")
    op.drop_constraint("ck_users_account_type", "users", type_="check")
    op.execute("UPDATE users SET account_type = 'subscriber' WHERE account_type = 'customer'")
    op.create_check_constraint(
        "ck_users_account_type",
        "users",
        "account_type IN ('demo', 'subscriber', 'enterprise')",
    )
    op.alter_column(
        "users",
        "account_type",
        existing_type=sa.String(length=20),
        server_default="demo",
    )
