"""
SimpleBankOrderly - Shared pytest fixtures.
Version: 1.8.0

Central place for the fixtures both test files reuse: the isolated file-backed
bank, its controller, the MySQL throwaway-table store, the pure factories, and
the security/robustness doubles (stub store, db-store factory). Helper
functions and data live in bank_test_helpers.py; the theme snapshot fixture is
autouse so a theme test can never leak a palette into another test.
"""

import os

import pytest

import theme
from bank_controller import BankFormController
from bank_store import AccountStore, BankService, TransactionLog
from bank_test_helpers import (DB_TEST_TABLE, BankHarness, FakeClock,
                               dummy_customers, make_customer)


# ------------------------- theme isolation -------------------------
@pytest.fixture(autouse=True)
def restore_active_theme():
    """Snapshot the shared THEME dict and restore it after every test.

    NOTABLE: theme.apply_theme mutates THEME in place, so without this a theme
    test could leak its palette into later tests (the app and tests share the
    same dict object).
    """
    snapshot = dict(theme.THEME)
    yield
    theme.THEME.clear()
    theme.THEME.update(snapshot)


# ------------------------- file-backed bank -------------------------
@pytest.fixture
def bank(tmp_path):
    """Fresh, isolated BankService writing to tmp_path with a frozen clock."""
    clock = FakeClock()
    account_file = tmp_path / "accounts.txt"
    log_file = tmp_path / "transactions.txt"
    service = BankService(AccountStore(account_file),
                          TransactionLog(log_file, clock=clock),
                          clock=clock,
                          snapshot_path=tmp_path / "balances.txt")
    return BankHarness(service, account_file, log_file, clock)


@pytest.fixture
def john(bank):
    """PDS baseline: account 1000 for John A Doe with a $500.00 balance."""
    bank.service.create_account("John", "A", "Doe", "500")
    return bank


@pytest.fixture
def seeded(john):
    """PDS baseline plus account 1001 for park h j with $100.00."""
    john.service.create_account("park", "h", "j", "100")
    return john


@pytest.fixture
def controller(bank):
    """Headless controller over the fresh bank and the same frozen clock."""
    return BankFormController(bank.service, clock=bank.clock)


@pytest.fixture
def john_controller(john):
    """Headless controller with account 1000 really loaded into the form."""
    form = BankFormController(john.service, clock=john.clock)
    form.load_customer(john.service.lookup_account(1000))
    return form


# ------------------------- MySQL throwaway table -------------------------
@pytest.fixture
def mysql_store():
    """Throwaway customers_test table; skips when MySQL is not reachable."""
    db_module = pytest.importorskip("db_store")
    if not db_module.MYSQL_CONNECTOR_AVAILABLE:
        pytest.skip("mysql-connector-python is not installed")
    try:
        store = db_module.MySqlAccountStore(table_name=DB_TEST_TABLE)
        store.ensure_schema()
        cursor = store.connection.cursor()
        cursor.execute(f"DELETE FROM {DB_TEST_TABLE}")
        store.connection.commit()
        cursor.close()
    except Exception as connection_error:  # server down / auth refused
        pytest.skip(f"MySQL unavailable: {connection_error}")
    yield store
    # NOTABLE: the throwaway table is dropped, never the real customers table.
    cursor = store.connection.cursor()
    cursor.execute(f"DROP TABLE IF EXISTS {DB_TEST_TABLE}")
    store.connection.commit()
    cursor.close()
    store.close()


@pytest.fixture
def db_store_factory():
    """Builds MySQL stores on unique throwaway tables; drops them on teardown.

    NOTABLE: unique names (pid + counter) mean two stores in one test do not
    collide, which the concurrency tests need (each store gets its own
    connection/table).
    """
    db_module = pytest.importorskip("db_store")
    if not db_module.MYSQL_CONNECTOR_AVAILABLE:
        pytest.skip("mysql-connector-python is not installed")
    created_stores = []
    counter = {"value": 0}

    def make_store(table_name=None):
        counter["value"] += 1
        resolved_name = table_name or f"customers_audit_{os.getpid()}_{counter['value']}"
        try:
            store = db_module.MySqlAccountStore(table_name=resolved_name)
            store.ensure_schema()
        except Exception as connection_error:
            pytest.skip(f"MySQL unavailable: {connection_error}")
        created_stores.append(store)
        return store

    yield make_store
    for store in created_stores:
        try:
            cursor = store.connection.cursor()
            cursor.execute(f"DROP TABLE IF EXISTS {store.table_name}")
            store.connection.commit()
            cursor.close()
        except Exception:  # already gone / connection dead
            pass
        try:
            store.close()
        except Exception:
            pass


@pytest.fixture
def db_bank(db_store_factory, tmp_path):
    """A BankService over a fresh MySQL throwaway table + temp transaction log."""
    store = db_store_factory()
    clock = FakeClock()
    log_file = tmp_path / "transactions.txt"
    service = BankService(store, TransactionLog(log_file, clock=clock),
                          clock=clock,
                          snapshot_path=tmp_path / "balances.txt")
    return BankHarness(service, None, log_file, clock)


# ------------------------- factories / doubles -------------------------
@pytest.fixture
def customer_factory():
    """Callable building a Customer with defaults; override any field."""
    return make_customer


@pytest.fixture
def dummy_customer_list():
    """A small reusable roster of distinct customers."""
    return dummy_customers()


@pytest.fixture
def stub_store():
    """In-memory AccountStore stand-in (pass fail_on=... in the test)."""
    from bank_test_helpers import StubAccountStore
    return StubAccountStore
