from sqlalchemy import Column, String, Text, ForeignKey, UniqueConstraint, JSON
from .db import Base
import uuid


def _uuid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=_uuid)
    email = Column(Text, unique=True, nullable=False)


class Role(Base):
    __tablename__ = "roles"
    id = Column(String, primary_key=True, default=_uuid)
    name = Column(Text, unique=True, nullable=False)


class UserRole(Base):
    __tablename__ = "user_roles"
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    role_id = Column(String, ForeignKey("roles.id"), primary_key=True)


class Permission(Base):
    __tablename__ = "permissions"
    id = Column(String, primary_key=True, default=_uuid)
    role_id = Column(String, ForeignKey("roles.id"), nullable=False)
    action = Column(String(16), nullable=False)  # 'SELECT'
    resource_pattern = Column(Text, nullable=False)


class Table(Base):
    __tablename__ = "tables"
    id = Column(String, primary_key=True, default=_uuid)
    db = Column(Text, nullable=False)
    schema = Column(Text, nullable=False)
    name = Column(Text, nullable=False)
    columns = Column(JSON, nullable=False)
    tags = Column(JSON, nullable=False, default=dict)
    __table_args__ = (UniqueConstraint("db", "schema", "name", name="uq_tbl"),)
