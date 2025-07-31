"""
Tests for catalog API endpoints
"""

from pytest_mock import MockerFixture
from expects import expect, have_key, equal, have_length
from faker import Faker

fake = Faker()


def test_list_tables_success(mocker: MockerFixture, client, mock_catalog_response):
    """Test successful list tables request with default parameters"""
    mock_get_catalog_tables = mocker.patch("app.api.v1.catalog.get_catalog_tables")
    mock_get_catalog_tables.return_value = mock_catalog_response

    response = client.get("/v1/catalog/tables")
    items = response.json()["items"]
    page = response.json()["page"]
    total = response.json()["total"]

    expect(response.status_code).to(equal(200))
    expect(response.json()).to(have_key("items"))
    expect(response.json()).to(have_key("page"))
    expect(response.json()).to(have_key("total"))
    expect(page).to(equal(1))
    expect(total).to(equal(1))
    expect(items).to(have_length(1))
    mock_get_catalog_tables.assert_called_once()


def test_list_tables_with_datasource_filter(mocker: MockerFixture, client):
    """Test list tables with datasource filter"""
    mock_get_catalog_tables = mocker.patch("app.api.v1.catalog.get_catalog_tables")
    mock_get_catalog_tables.return_value = {
        "items": [],
        "page": 1,
        "total": 0,
    }
    datasource = fake.word()

    response = client.get(f"/v1/catalog/tables?datasource={datasource}")
    call_args = mock_get_catalog_tables.call_args
    arg_datasource = call_args[1]["datasource"]

    expect(response.status_code).to(equal(200))
    expect(arg_datasource).to(equal(datasource))
    mock_get_catalog_tables.assert_called_once()


def test_list_tables_with_db_filter(mocker: MockerFixture, client):
    """Test list tables with database filter"""
    mock_get_catalog_tables = mocker.patch("app.api.v1.catalog.get_catalog_tables")
    mock_get_catalog_tables.return_value = {
        "items": [],
        "page": 1,
        "total": 0,
    }
    db = fake.word()

    response = client.get(f"/v1/catalog/tables?db={db}")
    call_args = mock_get_catalog_tables.call_args
    arg_db = call_args[1]["db"]

    expect(response.status_code).to(equal(200))
    expect(arg_db).to(equal(db))
    mock_get_catalog_tables.assert_called_once()


def test_list_tables_with_search_filter(mocker: MockerFixture, client):
    """Test list tables with search filter"""
    mock_get_catalog_tables = mocker.patch("app.api.v1.catalog.get_catalog_tables")
    mock_get_catalog_tables.return_value = {
        "items": [],
        "page": 1,
        "total": 0,
    }
    search = fake.word()

    response = client.get(f"/v1/catalog/tables?search={search}")
    call_args = mock_get_catalog_tables.call_args
    arg_search = call_args[1]["search"]

    expect(response.status_code).to(equal(200))
    expect(arg_search).to(equal(search))
    mock_get_catalog_tables.assert_called_once()


def test_list_tables_with_pagination(mocker: MockerFixture, client):
    """Test list tables with pagination parameters"""
    mock_get_catalog_tables = mocker.patch("app.api.v1.catalog.get_catalog_tables")
    mock_get_catalog_tables.return_value = {
        "items": [],
        "page": 2,
        "total": 50,
    }

    response = client.get("/v1/catalog/tables?page=2&page_size=10")
    call_args = mock_get_catalog_tables.call_args
    arg_page = call_args[1]["page"]
    arg_page_size = call_args[1]["page_size"]

    expect(response.status_code).to(equal(200))
    expect(arg_page).to(equal(2))
    expect(arg_page_size).to(equal(10))
    mock_get_catalog_tables.assert_called_once()


def test_list_tables_with_all_filters(mocker: MockerFixture, client):
    """Test list tables with all filters applied"""
    mock_get_catalog_tables = mocker.patch("app.api.v1.catalog.get_catalog_tables")
    mock_get_catalog_tables.return_value = {
        "items": [],
        "page": 1,
        "total": 0,
    }
    datasource = fake.word()
    db = fake.word()
    search = fake.word()
    query_params = (
        f"datasource={datasource}&db={db}&search={search}&" f"page=1&page_size=5"
    )
    response = client.get(f"/v1/catalog/tables?{query_params}")
    call_args = mock_get_catalog_tables.call_args
    arg_datasource = call_args[1]["datasource"]
    arg_db = call_args[1]["db"]
    arg_search = call_args[1]["search"]
    arg_page = call_args[1]["page"]
    arg_page_size = call_args[1]["page_size"]

    expect(response.status_code).to(equal(200))

    expect(arg_datasource).to(equal(datasource))
    expect(arg_db).to(equal(db))
    expect(arg_search).to(equal(search))
    expect(arg_page).to(equal(1))
    expect(arg_page_size).to(equal(5))
    mock_get_catalog_tables.assert_called_once()


def test_list_tables_invalid_page_number(client):
    """Test list tables with invalid page number"""
    response = client.get("/v1/catalog/tables?page=0")

    expect(response.status_code).to(equal(422))


def test_list_tables_invalid_page_size_too_small(client):
    """Test list tables with page size too small"""
    response = client.get("/v1/catalog/tables?page_size=0")

    expect(response.status_code).to(equal(422))


def test_list_tables_invalid_page_size_too_large(client):
    """Test list tables with page size too large"""
    response = client.get("/v1/catalog/tables?page_size=1001")

    expect(response.status_code).to(equal(422))


def test_list_tables_database_error(mocker: MockerFixture, client):
    """Test list tables when database error occurs"""
    mock_get_total_count = mocker.patch("app.utils.catalog.get_total_count")
    mock_get_total_count.side_effect = Exception("Database connection failed")

    response = client.get("/v1/catalog/tables")
    response_data = response.json()

    expect(response.status_code).to(equal(500))
    expect(response_data).to(have_key("detail"))
    expect(response_data["detail"]).to(have_key("error"))
    expect(response_data["detail"]).to(have_key("type"))
    expect(response_data["detail"]["type"]).to(equal("database_error"))


def test_list_tables_pagination_error(mocker: MockerFixture, client):
    """Test list tables when pagination query fails"""
    mock_get_paginated_rows = mocker.patch("app.utils.catalog.get_paginated_rows")
    mock_get_paginated_rows.side_effect = Exception("Invalid page number")

    response = client.get("/v1/catalog/tables?page=999&page_size=10")
    response_data = response.json()

    expect(response.status_code).to(equal(500))
    expect(response_data).to(have_key("detail"))
    expect(response_data["detail"]).to(have_key("error"))
    expect(response_data["detail"]).to(have_key("type"))
    expect(response_data["detail"]["type"]).to(equal("database_error"))


def test_list_tables_response_structure(mocker: MockerFixture, client):
    """Test that the response structure is correct"""
    mock_get_catalog_tables = mocker.patch("app.api.v1.catalog.get_catalog_tables")
    mock_get_catalog_tables.return_value = {
        "items": [
            {
                "datasource": "test_datasource",
                "db": "test_db",
                "table": "test_table",
                "columns": [
                    {"name": "id", "type": "integer"},
                    {"name": "name", "type": "string"},
                ],
            }
        ],
        "page": 1,
        "total": 1,
    }

    response = client.get("/v1/catalog/tables")
    response_data = response.json()
    items = response_data["items"]
    page = response_data["page"]
    total = response_data["total"]
    item = items[0]

    expect(response.status_code).to(equal(200))
    expect(response_data).to(have_key("items"))
    expect(response_data).to(have_key("page"))
    expect(response_data).to(have_key("total"))
    expect(page).to(equal(1))
    expect(total).to(equal(1))
    expect(items).to(have_length(1))
    expect(item).to(have_key("datasource"))
    expect(item).to(have_key("db"))
    expect(item).to(have_key("table"))
    expect(item).to(have_key("columns"))
    expect(item["columns"]).to(have_length(2))


def test_list_tables_empty_result(mocker: MockerFixture, client):
    """Test list tables with empty result"""
    mock_get_catalog_tables = mocker.patch("app.api.v1.catalog.get_catalog_tables")
    mock_get_catalog_tables.return_value = {
        "items": [],
        "page": 1,
        "total": 0,
    }

    response = client.get("/v1/catalog/tables")
    response_data = response.json()

    expect(response.status_code).to(equal(200))
    expect(response_data["items"]).to(equal([]))
    expect(response_data["total"]).to(equal(0))
    expect(response_data["page"]).to(equal(1))


def test_list_tables_multiple_items(mocker: MockerFixture, client):
    """Test list tables with multiple items in response"""
    mock_get_catalog_tables = mocker.patch("app.api.v1.catalog.get_catalog_tables")
    mock_get_catalog_tables.return_value = {
        "items": [
            {
                "datasource": "ds1",
                "db": "db1",
                "table": "table1",
                "columns": [{"name": "id", "type": "integer"}],
            },
            {
                "datasource": "ds2",
                "db": "db2",
                "table": "table2",
                "columns": [{"name": "name", "type": "string"}],
            },
        ],
        "page": 1,
        "total": 2,
    }

    response = client.get("/v1/catalog/tables")
    response_data = response.json()
    items = response_data["items"]
    item = items[0]

    expect(response.status_code).to(equal(200))
    expect(items).to(have_length(2))
    expect(response_data["total"]).to(equal(2))
    expect(item["table"]).to(equal("table1"))
    expect(items[1]["table"]).to(equal("table2"))
