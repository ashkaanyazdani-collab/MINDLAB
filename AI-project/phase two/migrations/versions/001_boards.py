from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None


def upgrade():
    op.create_table(
        "boards",
        sa.Column("session_hash", sa.String(64), primary_key=True),
        sa.Column("cell", sa.Integer(), nullable=True),
        sa.CheckConstraint("cell BETWEEN 0 AND 24", name="valid_cell"),
    )


def downgrade():
    raise RuntimeError("Rollback would discard saved moves. Use a forward migration.")
