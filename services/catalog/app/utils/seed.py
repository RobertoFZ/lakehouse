"""
Database seeding utilities
"""

from app.config.database import engine, Base, SessionLocal
from app.models import User, Role, UserRole, Permission, CatalogTable


def seed():
    """Seed the database with initial data."""
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as s:
        # Create roles
        analyst = Role(name="analyst")
        admin = Role(name="admin")
        data_scientist = Role(name="data_scientist")
        
        # Create users
        user = User(email="demo@example.com")
        admin_user = User(email="admin@example.com")
        scientist_user = User(email="scientist@example.com")
        
        s.add_all([analyst, admin, data_scientist, user, admin_user, scientist_user])
        s.flush()
        
        # Assign roles to users
        s.add(UserRole(user_id=user.id, role_id=analyst.id))
        s.add(UserRole(user_id=admin_user.id, role_id=admin.id))
        s.add(UserRole(user_id=scientist_user.id, role_id=data_scientist.id))
        
        # Create permissions for Athena-compatible table patterns
        s.add_all(
            [
                # Analyst can access sales data
                Permission(
                    role_id=analyst.id,
                    action="SELECT",
                    resource_pattern="awsdatacatalog.sales.*",
                ),
                # Admin can access everything
                Permission(
                    role_id=admin.id,
                    action="SELECT",
                    resource_pattern="awsdatacatalog.*.*",
                ),
                # Data scientist can access analytics data
                Permission(
                    role_id=data_scientist.id,
                    action="SELECT",
                    resource_pattern="awsdatacatalog.analytics.*",
                ),
                # Additional permissions for specific tables
                Permission(
                    role_id=analyst.id,
                    action="SELECT",
                    resource_pattern="awsdatacatalog.sales.customers",
                ),
                Permission(
                    role_id=analyst.id,
                    action="SELECT",
                    resource_pattern="awsdatacatalog.sales.orders",
                ),
                Permission(
                    role_id=analyst.id,
                    action="SELECT",
                    resource_pattern="awsdatacatalog.sales.products",
                ),
            ]
        )
        
        # Create catalog tables with Athena-compatible structure
        s.add_all(
            [
                # Sales database - customers table
                CatalogTable(
                    datasource="awsdatacatalog",
                    db="sales",
                    name="customers",
                    columns=[
                        {"name": "customer_id", "type": "bigint"},
                        {"name": "name", "type": "varchar"},
                        {"name": "email", "type": "varchar"},
                        {"name": "region", "type": "varchar"},
                        {"name": "country", "type": "varchar"},
                        {"name": "created_at", "type": "timestamp"},
                        {"name": "status", "type": "varchar"},
                    ],
                ),
                # Sales database - orders table
                CatalogTable(
                    datasource="awsdatacatalog",
                    db="sales",
                    name="orders",
                    columns=[
                        {"name": "order_id", "type": "bigint"},
                        {"name": "customer_id", "type": "bigint"},
                        {"name": "product_id", "type": "bigint"},
                        {"name": "quantity", "type": "integer"},
                        {"name": "total", "type": "double"},
                        {"name": "order_date", "type": "date"},
                        {"name": "status", "type": "varchar"},
                        {"name": "shipping_address", "type": "varchar"},
                    ],
                ),
                # Sales database - products table
                CatalogTable(
                    datasource="awsdatacatalog",
                    db="sales",
                    name="products",
                    columns=[
                        {"name": "product_id", "type": "bigint"},
                        {"name": "name", "type": "varchar"},
                        {"name": "category", "type": "varchar"},
                        {"name": "price", "type": "double"},
                        {"name": "description", "type": "varchar"},
                        {"name": "in_stock", "type": "boolean"},
                        {"name": "created_at", "type": "timestamp"},
                    ],
                ),
                # Analytics database - user_behavior table
                CatalogTable(
                    datasource="awsdatacatalog",
                    db="analytics",
                    name="user_behavior",
                    columns=[
                        {"name": "user_id", "type": "bigint"},
                        {"name": "session_id", "type": "varchar"},
                        {"name": "page_url", "type": "varchar"},
                        {"name": "time_spent", "type": "integer"},
                        {"name": "event_type", "type": "varchar"},
                        {"name": "timestamp", "type": "timestamp"},
                        {"name": "device_type", "type": "varchar"},
                    ],
                ),
                # Analytics database - metrics table
                CatalogTable(
                    datasource="awsdatacatalog",
                    db="analytics",
                    name="metrics",
                    columns=[
                        {"name": "metric_id", "type": "bigint"},
                        {"name": "metric_name", "type": "varchar"},
                        {"name": "value", "type": "double"},
                        {"name": "date", "type": "date"},
                        {"name": "dimension", "type": "varchar"},
                        {"name": "category", "type": "varchar"},
                    ],
                ),
            ]
        )
        s.commit()
        
        print(f"[seed] demo user id: {user.id} (email: {user.email})")
        print(f"[seed] admin user id: {admin_user.id} (email: {admin_user.email})")
        print(
            f"[seed] scientist user id: {scientist_user.id} "
            f"(email: {scientist_user.email})"
        )
        print(
            "[seed] Created tables: awsdatacatalog.sales.customers, "
            "awsdatacatalog.sales.orders, awsdatacatalog.sales.products"
        )
        print(
            "[seed] Created tables: awsdatacatalog.analytics.user_behavior, "
            "awsdatacatalog.analytics.metrics"
        )


if __name__ == "__main__":
    seed()
