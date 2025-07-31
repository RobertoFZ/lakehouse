"""
Factories for catalog test data generation using factory-boy
"""

import factory
from factory import Faker

from app.models.catalog import CatalogTable


class CatalogTableFactory(factory.alchemy.SQLAlchemyModelFactory):
    """Factory for creating CatalogTable instances"""

    class Meta:
        model = CatalogTable
        sqlalchemy_session = None  # Will be set in tests
        sqlalchemy_session_persistence = "flush"

    datasource = Faker("word")
    db = Faker("word")
    name = Faker("word")
    columns = factory.LazyFunction(
        lambda: [
            {"name": "id", "type": "integer"},
            {"name": "name", "type": "string"},
            {"name": "created_at", "type": "timestamp"},
        ]
    )
