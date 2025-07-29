"""
Database seeding utilities
"""

from app.config.database import engine, Base, SessionLocal
from app.models import User, Role, UserRole, Permission, CatalogTable


def seed():
    """Seed the database with initial data."""
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as s:
        analyst = Role(name="analyst")
        admin = Role(name="admin")
        user = User(email="demo@example.com")
        admin_user = User(email="admin@example.com")
        s.add_all([analyst, admin, user, admin_user])
        s.flush()
        s.add(UserRole(user_id=user.id, role_id=analyst.id))
        s.add(UserRole(user_id=admin_user.id, role_id=admin.id))
        s.add_all(
            [
                Permission(
                    role_id=analyst.id,
                    action="SELECT",
                    resource_pattern="awsdatacatalog.sales.*",
                ),
                Permission(
                    role_id=admin.id,
                    action="SELECT",
                    resource_pattern="awsdatacatalog.*.*",
                ),
            ]
        )
        s.add_all(
            [
                CatalogTable(
                    db="sales",
                    schema="public",
                    name="orders",
                    columns=[
                        {"name": "order_id", "type": "bigint"},
                        {"name": "amount", "type": "double"},
                    ],
                    tags={"pii": False},
                ),
                CatalogTable(
                    db="sales",
                    schema="public",
                    name="customers",
                    columns=[
                        {"name": "customer_id", "type": "bigint"},
                        {"name": "email", "type": "string"},
                    ],
                    tags={"pii": True},
                ),
            ]
        )
        s.commit()
        print(f"[seed] demo user id: {user.id} (email: {user.email})")
        print(f"[seed] admin user id: {admin_user.id} (email: {admin_user.email})")


if __name__ == "__main__":
    seed()
