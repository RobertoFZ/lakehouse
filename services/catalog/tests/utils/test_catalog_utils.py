"""
Tests for catalog utility functions
"""

from sqlalchemy.orm import Session
from expects import expect, equal, have_length
from faker import Faker

from app.utils.catalog import build_catalog_query
from tests.factories.catalog import CatalogTableFactory

fake = Faker()


def test_build_catalog_query_no_filters(session: Session):
    """Test build_catalog_query with no filters"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    CatalogTableFactory.create_batch(3)
    query = build_catalog_query()

    result = session.execute(query).scalars().all()

    expect(result).to(have_length(3))


def test_build_catalog_query_with_datasource_filter(session: Session):
    """Test build_catalog_query with datasource filter"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    datasource1 = fake.word()
    datasource2 = fake.word()
    CatalogTableFactory.create_batch(2, datasource=datasource1)
    CatalogTableFactory.create_batch(1, datasource=datasource2)
    query = build_catalog_query(datasource=datasource1)

    result = session.execute(query).scalars().all()

    expect(result).to(have_length(2))
    for table in result:
        expect(table.datasource).to(equal(datasource1))


def test_build_catalog_query_with_db_filter(session: Session):
    """Test build_catalog_query with database filter"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    db1 = fake.word()
    db2 = fake.word()
    CatalogTableFactory.create_batch(2, db=db1)
    CatalogTableFactory.create_batch(1, db=db2)
    query = build_catalog_query(db=db1)

    result = session.execute(query).scalars().all()

    expect(result).to(have_length(2))
    for table in result:
        expect(table.db).to(equal(db1))


def test_build_catalog_query_with_search_filter(session: Session):
    """Test build_catalog_query with search filter"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    search_term = fake.word()
    table_name = f"{search_term}_table"
    CatalogTableFactory(name=table_name)
    CatalogTableFactory(name=fake.word())
    CatalogTableFactory(name=fake.word())
    query = build_catalog_query(search=search_term)

    result = session.execute(query).scalars().all()

    expect(result).to(have_length(1))
    expect(result[0].name).to(equal(table_name))


def test_build_catalog_query_with_search_filter_partial_match(session: Session):
    """Test build_catalog_query with partial search match"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    search_term = fake.word()
    CatalogTableFactory(name=f"{search_term}_profiles")
    CatalogTableFactory(name=f"{search_term}_sessions")
    CatalogTableFactory(name=fake.word())

    query = build_catalog_query(search=search_term)

    result = session.execute(query).scalars().all()

    expect(result).to(have_length(2))
    for table in result:
        expect(search_term in table.name.lower()).to(equal(True))


def test_build_catalog_query_with_all_filters(session: Session):
    """Test build_catalog_query with all filters applied"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    datasource = fake.word()
    db = fake.word()
    search_term = fake.word()
    table_name = f"{search_term}_table"

    CatalogTableFactory(datasource=datasource, db=db, name=table_name)
    CatalogTableFactory(datasource=datasource, db=fake.word(), name=table_name)
    CatalogTableFactory(datasource=fake.word(), db=db, name=table_name)
    CatalogTableFactory(datasource=datasource, db=db, name=fake.word())
    query = build_catalog_query(datasource=datasource, db=db, search=search_term)

    result = session.execute(query).scalars().all()
    table = result[0]

    expect(result).to(have_length(1))
    expect(table.datasource).to(equal(datasource))
    expect(table.db).to(equal(db))
    expect(table.name).to(equal(table_name))


def test_build_catalog_query_case_insensitive_search(session: Session):
    """Test build_catalog_query with case-insensitive search"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    search_term = fake.word()
    CatalogTableFactory(name=search_term.capitalize())
    CatalogTableFactory(name=search_term.upper())
    CatalogTableFactory(name=fake.word())
    query = build_catalog_query(search=search_term)

    result = session.execute(query).scalars().all()

    expect(result).to(have_length(2))
    for table in result:
        expect(search_term in table.name.lower()).to(equal(True))


def test_build_catalog_query_empty_result(session: Session):
    """Test build_catalog_query returns empty result when no matches"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    datasource = fake.word()
    db = fake.word()
    table_name = fake.word()
    CatalogTableFactory(datasource=datasource, db=db, name=table_name)
    query = build_catalog_query(datasource="nonexistent")

    result = session.execute(query).scalars().all()

    expect(result).to(have_length(0))


def test_build_catalog_query_multiple_conditions(session: Session):
    """Test build_catalog_query with multiple conditions"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    datasource = fake.word()
    db = fake.word()
    table_name1 = fake.word()
    table_name2 = fake.word()

    CatalogTableFactory(datasource=datasource, db=db, name=table_name1)
    CatalogTableFactory(datasource=datasource, db=db, name=table_name2)
    CatalogTableFactory(datasource=fake.word(), db=db, name=table_name1)
    CatalogTableFactory(datasource=datasource, db=fake.word(), name=table_name1)
    query = build_catalog_query(datasource=datasource, db=db)

    result = session.execute(query).scalars().all()

    expect(result).to(have_length(2))
    for table in result:
        expect(table.datasource).to(equal(datasource))
        expect(table.db).to(equal(db))


def test_build_catalog_query_special_characters_in_search(session: Session):
    """Test build_catalog_query with special characters in search"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    search_term = fake.word()
    CatalogTableFactory(name=f"{search_term}_table")
    CatalogTableFactory(name=f"{search_term}-data")
    CatalogTableFactory(name=fake.word())
    query = build_catalog_query(search=f"{search_term}-")

    result = session.execute(query).scalars().all()

    expect(result).to(have_length(1))
    expect(result[0].name).to(equal(f"{search_term}-data"))


def test_build_catalog_query_none_filters(session: Session):
    """Test build_catalog_query with None values for filters"""
    CatalogTableFactory._meta.sqlalchemy_session = session
    CatalogTableFactory.create_batch(3)
    query = build_catalog_query(datasource=None, db=None, search=None)

    result = session.execute(query).scalars().all()

    expect(result).to(have_length(3))
