"""Add pgvector and change embedding column types

Revision ID: 1001_add_pgvector
Revises: 
Create Date: 2026-07-16 18:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


# revision identifiers, used by Alembic.
revision: str = '1001_add_pgvector'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Enable pgvector extension
    op.execute("CREATE EXTENSION IF NOT EXISTS vector;")

    # 2. Add Vector columns to candidates and jobs
    # Note: If this is an existing database with JSON columns, we would alter the type.
    # Since this is the initial schema generation for embeddings in vector form,
    # we assume tables might already exist and need altering.
    
    # We will first try to alter the column. If the tables are freshly created by another
    # script, this might need adjustment, but since we are replacing JSON with Vector,
    # we can alter the type directly.
    
    op.execute("ALTER TABLE candidates ALTER COLUMN embedding TYPE vector(384) USING NULL;")
    op.execute("ALTER TABLE jobs ALTER COLUMN embedding TYPE vector(384) USING NULL;")


def downgrade() -> None:
    op.execute("ALTER TABLE candidates ALTER COLUMN embedding TYPE json USING NULL;")
    op.execute("ALTER TABLE jobs ALTER COLUMN embedding TYPE json USING NULL;")
    
    op.execute("DROP EXTENSION IF EXISTS vector;")
