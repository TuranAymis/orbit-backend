"""Add private group gallery images."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "c6d7e8f901ab"
down_revision = "b5c6d7e8f901"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "group_gallery_images",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("group_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("groups.id", ondelete="CASCADE"), nullable=False),
        sa.Column("uploader_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("storage_key", sa.String(64), nullable=False, unique=True),
        sa.Column("content_type", sa.String(32), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_group_gallery_images_group_created", "group_gallery_images", ["group_id", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_group_gallery_images_group_created", table_name="group_gallery_images")
    op.drop_table("group_gallery_images")
