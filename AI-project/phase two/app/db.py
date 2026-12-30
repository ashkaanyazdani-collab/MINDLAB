import os

from sqlalchemy import CheckConstraint, Column, Integer, MetaData, String, Table, create_engine

engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True, connect_args={"connect_timeout": 3})
metadata = MetaData()
boards = Table(
    "boards", metadata,
    Column("session_hash", String(64), primary_key=True),
    Column("cell", Integer, nullable=True),
    CheckConstraint("cell BETWEEN 0 AND 24", name="valid_cell"),
)
