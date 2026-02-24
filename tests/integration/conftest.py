"""Integration test fixtures — require live API credentials."""

import pytest


# Database IDs (for pages.create parent)
@pytest.fixture(scope="session")
def notion_contacts_db(notion_db_ids):
    return notion_db_ids["contacts"]


@pytest.fixture(scope="session")
def notion_companies_db(notion_db_ids):
    return notion_db_ids["companies"]


@pytest.fixture(scope="session")
def notion_deals_db(notion_db_ids):
    return notion_db_ids["deals"]


@pytest.fixture(scope="session")
def notion_interactions_db(notion_db_ids):
    return notion_db_ids["interactions"]


# Data Source IDs (for data_sources.query / data_sources.retrieve)
@pytest.fixture(scope="session")
def notion_contacts_ds(notion_ds_ids):
    return notion_ds_ids["contacts"]


@pytest.fixture(scope="session")
def notion_companies_ds(notion_ds_ids):
    return notion_ds_ids["companies"]


@pytest.fixture(scope="session")
def notion_deals_ds(notion_ds_ids):
    return notion_ds_ids["deals"]


@pytest.fixture(scope="session")
def notion_interactions_ds(notion_ds_ids):
    return notion_ds_ids["interactions"]
