"""
SimpleBankOrderly - Security, robustness, and edge-case audit tests.
Version: 1.8.0

The "try to break it" companion to test_bank.py. Categories:
    A  SQL-injection payloads (table names + values) are inert
    B  database connection drops are caught and fail gracefully
    C  database constraint violations are translated, not crashed on
    D  parse_positive_amount + GUI/controller input edges
    E  decimal money precision (no float drift)
    F  concurrent/rapid transaction races (no lost update, no overdraft)

DB-backed tests self-skip when mysql-connector-python or the server is
unavailable, and always use throwaway tables (never the real `customers` table).
"""

__version__ = "1.8.0"

import os
import threading
from decimal import Decimal

import pytest

import db_store
from bank_controller import BankFormController
from bank_store import (STORAGE_ERROR_MESSAGE, AccountStore, BankService,
                        TransactionLog, filter_accounts)
from bank_test_helpers import (FakeClock, StubAccountStore, dummy_customers,
                               make_customer, stored_balance)
from customer import (DEFAULT_ADDRESS, MAX_ADDRESS_LENGTH, MAX_NAME_LENGTH,
                      MAX_TRANSACTION_AMOUNT, as_money,
                      is_valid_optional_address, parse_positive_amount)
from storage_errors import ConnectionLostError, StorageError


# ------------------------- fake connections (for drop tests) -------------------------
class RaisedCursor:
    """Cursor whose execute() always raises the configured error."""

    def __init__(self, error):
        self.error = error

    def execute(self, *args, **kwargs):
        raise self.error

    def fetchone(self):
        return None

    def fetchall(self):
        return []

    def close(self):
        pass


class RaisedConnection:
    """Connection handing out cursors that raise (simulates a blown-up link)."""

    def __init__(self, error):
        self.error = error
        self.closed = False

    def cursor(self, **kwargs):
        return RaisedCursor(self.error)

    def commit(self):
        pass

    def rollback(self):
        pass

    def start_transaction(self):
        pass

    def close(self):
        self.closed = True


class GoodCursor:
    def execute(self, *args, **kwargs):
        pass

    def fetchone(self):
        return None

    def fetchall(self):
        return []

    def close(self):
        pass


class GoodConnection:
    """Healthy connection; used to prove the reconnect path works."""

    def __init__(self):
        self.closed = False

    def cursor(self, **kwargs):
        return GoodCursor()

    def commit(self):
        pass

    def rollback(self):
        pass

    def start_transaction(self):
        pass

    def close(self):
        self.closed = True


@pytest.fixture
def make_service(tmp_path):
    """Factory: BankService over any store, log isolated in tmp_path."""
    def build(store):
        clock = FakeClock()
        return BankService(store, TransactionLog(tmp_path / "tx.txt",
                                                 clock=clock),
                           clock=clock,
                           snapshot_path=tmp_path / "balances.txt")
    return build


# =========================================================================
# A. SQL injection audit
# =========================================================================
@pytest.mark.parametrize("bad_table_name", [
    "customers; DROP TABLE customers",
    "customers--",
    "customers`x",
    'cust"mers',
    "cust mers",
    "cust'mers",
    "customers;",
    "1customers",
    "customers/*x*/",
    "customers\nDROP",
    "",
    None,
    123,
])
def test_table_name_payloads_rejected(bad_table_name):
    """Injection: the interpolated table name is validated as an identifier."""
    with pytest.raises(ValueError):
        db_store._validate_table_name(bad_table_name)


@pytest.mark.parametrize("good_table_name",
                         ["customers", "customers_test", "_x", "A1",
                          "bank_customers_2"])
def test_table_name_identifiers_accepted(good_table_name):
    assert db_store._validate_table_name(good_table_name) == good_table_name


def test_constructor_rejects_unsafe_table_without_connecting():
    """Injection: a bad table name fails before any DB connection is made."""
    with pytest.raises(ValueError):
        db_store.MySqlAccountStore(table_name="customers; DROP TABLE customers")


def test_injected_name_value_is_stored_literally(db_store_factory):
    """Injection: a hostile name value is data, never executed as SQL."""
    store = db_store_factory()
    attack_name = "Robert'); DROP TABLE customers; --"
    store.add_customer(1000, "Doe", attack_name, "A", DEFAULT_ADDRESS, "500.00")
    assert store.find_account(1000).first_name == attack_name
    assert store.next_account_number() == 1001  # table still exists


def test_service_lookup_rejects_injection_strings(make_service):
    """Injection: the service int()-parses ids, so payloads simply miss."""
    service = make_service(StubAccountStore())
    assert service.lookup_account("1000 OR 1=1") is None
    assert service.lookup_account("1000; DROP TABLE customers") is None


def test_filter_accounts_injection_text_is_inert():
    """Injection: the pure lookup filter treats input as plain text."""
    customers = dummy_customers()
    before = list(customers)
    assert filter_accounts(customers, "'; DROP TABLE customers; --") == []
    assert customers == before


def test_service_search_injection_text_is_inert(make_service):
    service = make_service(StubAccountStore())
    assert service.search_accounts("'; DROP TABLE customers; --") == []


# =========================================================================
# B. Connection-drop / graceful failure
# =========================================================================
def test_create_account_graceful_on_next_id_failure(make_service):
    store = StubAccountStore(fail_on={"next_account_number": StorageError("boom")})
    customer, message = make_service(store).create_account("Jane", "", "Roe", "100")
    assert customer is None and message == STORAGE_ERROR_MESSAGE


def test_create_account_graceful_on_insert_failure(make_service):
    store = StubAccountStore(fail_on={"add_account": StorageError("boom")})
    customer, message = make_service(store).create_account("Jane", "", "Roe", "100")
    assert customer is None and message == STORAGE_ERROR_MESSAGE


def test_process_transaction_graceful_on_lookup_failure(make_service):
    store = StubAccountStore(fail_on={"find_account": StorageError("boom")})
    succeeded, message, customer = make_service(store).process_transaction(
        1000, "Deposit", "10")
    assert succeeded is False and message == STORAGE_ERROR_MESSAGE
    assert customer is None


def test_process_transaction_graceful_on_write_failure(make_service):
    store = StubAccountStore(fail_on={"apply_transaction": StorageError("boom")})
    succeeded, message, _ = make_service(store).process_transaction(
        1000, "Deposit", "10")
    assert succeeded is False and message == STORAGE_ERROR_MESSAGE
    assert store.find_account(1000).current_balance == Decimal("500.00")  # untouched


def test_update_account_graceful_on_write_failure(make_service):
    store = StubAccountStore(fail_on={"update_account": StorageError("boom")})
    succeeded, message, customer = make_service(store).update_account(
        1000, "Jane", "", "Doe", "1 Main St")
    assert succeeded is False and message == STORAGE_ERROR_MESSAGE
    assert customer is not None


def test_search_and_list_graceful_on_read_failure(make_service):
    store = StubAccountStore(fail_on={"read_all_accounts": StorageError("boom")})
    service = make_service(store)
    assert service.search_accounts("Doe") == []
    assert service.list_accounts_alphabetically() == []


def test_controller_update_graceful_when_service_raises(john):
    """Controller: a StorageError from the service becomes a ViewUpdate.error."""
    form = BankFormController(john.service, clock=john.clock)
    form.load_customer(john.service.lookup_account(1000))
    form.state.transaction_amount = "10"

    def explode(*args, **kwargs):
        raise StorageError("database down")

    john.service.process_transaction = explode
    update = form.update_transaction()
    assert update.error == "database down"
    assert form.state.transaction_amount == ""  # amount still cleared (PDS 9)


def test_mysql_store_translates_integrity_error():
    """DB: a constraint error is translated to StorageError, not leaked raw."""
    mysql = pytest.importorskip("mysql.connector")
    bad_connection = RaisedConnection(mysql.errors.IntegrityError(msg="dup"))
    store = db_store.MySqlAccountStore(connection=bad_connection,
                                       table_name="customers_test")
    with pytest.raises(StorageError):
        store.find_account(1000)


def test_mysql_store_operational_error_without_owning_connection():
    """DB: a drop on an injected connection becomes a ConnectionLostError."""
    mysql = pytest.importorskip("mysql.connector")
    bad_connection = RaisedConnection(mysql.errors.OperationalError(msg="lost"))
    store = db_store.MySqlAccountStore(connection=bad_connection,
                                       table_name="customers_test")
    with pytest.raises(ConnectionLostError):
        store.find_account(1000)


def test_mysql_store_reconnects_and_retries_once():
    """DB: a single dropped link is reconnected and the operation retried."""
    mysql = pytest.importorskip("mysql.connector")
    bad_connection = RaisedConnection(mysql.errors.OperationalError(msg="lost"))
    good_connection = GoodConnection()
    store = db_store.MySqlAccountStore(connection=bad_connection,
                                       table_name="customers_test")
    store._owns_connection = True
    store.config = {}
    store._connector = lambda **kwargs: good_connection
    store.update_balance(1000, "5.00")  # drop -> reconnect -> retry -> succeeds
    assert bad_connection.closed


def test_mysql_store_second_failure_is_connection_lost():
    """DB: when the retry also fails, ConnectionLostError is raised."""
    mysql = pytest.importorskip("mysql.connector")
    bad_connection = RaisedConnection(mysql.errors.OperationalError(msg="lost"))
    still_bad_connection = RaisedConnection(mysql.errors.OperationalError(msg="lost"))
    store = db_store.MySqlAccountStore(connection=bad_connection,
                                       table_name="customers_test")
    store._owns_connection = True
    store.config = {}
    store._connector = lambda **kwargs: still_bad_connection
    with pytest.raises(ConnectionLostError):
        store.update_balance(1000, "5.00")


def test_build_default_store_falls_back(monkeypatch):
    """DB: an unavailable database degrades to the file store with a warning."""
    class BoomStore:
        def __init__(self, *args, **kwargs):
            raise RuntimeError("db down")

    monkeypatch.setattr(db_store, "MySqlAccountStore", BoomStore)
    with pytest.warns(RuntimeWarning):
        store = db_store.build_default_account_store()
    assert isinstance(store, AccountStore)


def test_db_killed_connection_is_handled(db_store_factory):
    """DB: a real KILL is survived (reconnected) or fails gracefully."""
    mysql = pytest.importorskip("mysql.connector")
    store = db_store_factory()
    store.add_customer(1000, "Doe", "John", "A", DEFAULT_ADDRESS, "500.00")
    cursor = store.connection.cursor()
    cursor.execute("SELECT CONNECTION_ID()")
    (connection_id,) = cursor.fetchone()
    cursor.close()
    killer = mysql.connect(**db_store.default_connection_config())
    killer_cursor = killer.cursor()
    killer_cursor.execute(f"KILL {connection_id}")
    killer_cursor.close()
    killer.close()
    try:
        found = store.find_account(1000)
        assert found is not None and found.account_number == 1000
    except StorageError:
        pass  # graceful failure is also acceptable


# =========================================================================
# C. Database constraint violations
# =========================================================================
def test_duplicate_primary_key_rejected(mysql_store):
    mysql_store.add_customer(1000, "Doe", "John", "A", DEFAULT_ADDRESS, "500.00")
    with pytest.raises(StorageError):
        mysql_store.add_customer(1000, "Lee", "Ann", "", DEFAULT_ADDRESS, "10.00")


def test_not_null_first_name_rejected(mysql_store):
    with pytest.raises(StorageError):
        mysql_store.add_customer(1000, "Doe", None, "A", DEFAULT_ADDRESS, "1.00")


def test_overlong_first_name_rejected(mysql_store):
    with pytest.raises(StorageError):
        mysql_store.add_customer(1000, "Doe", "A" * (MAX_NAME_LENGTH + 1), "A",
                                 DEFAULT_ADDRESS, "1.00")


def test_negative_balance_insert_rejected(mysql_store):
    with pytest.raises(StorageError):
        mysql_store.add_customer(1000, "Doe", "John", "A", DEFAULT_ADDRESS, "-5.00")


def test_negative_balance_update_rejected(mysql_store):
    mysql_store.add_customer(1000, "Doe", "John", "A", DEFAULT_ADDRESS, "500.00")
    with pytest.raises(StorageError):
        mysql_store.update_balance(1000, "-1.00")


def test_middle_name_null_round_trips(mysql_store):
    mysql_store.add_customer(1000, "Doe", "John", None, DEFAULT_ADDRESS, "500.00")
    assert mysql_store.find_account(1000).middle_name == ""


def test_balance_check_constraint_exists(mysql_store):
    cursor = mysql_store.connection.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM information_schema.TABLE_CONSTRAINTS "
        "WHERE CONSTRAINT_SCHEMA = DATABASE() AND TABLE_NAME = %s "
        "AND CONSTRAINT_NAME = %s",
        (mysql_store.table_name,
         db_store.balance_check_name(mysql_store.table_name)))
    (constraint_count,) = cursor.fetchone()
    cursor.close()
    assert constraint_count == 1


def test_address_length_boundary():
    assert is_valid_optional_address("x" * MAX_ADDRESS_LENGTH) is True
    assert is_valid_optional_address("x" * (MAX_ADDRESS_LENGTH + 1)) is False


def test_app_rejects_overlong_name(bank):
    customer, message = bank.service.create_account(
        "A" * (MAX_NAME_LENGTH + 1), "", "Doe", "10")
    assert customer is None and "64" in message


# =========================================================================
# D. parse_positive_amount + GUI/controller edges
# =========================================================================
@pytest.mark.parametrize("raw_text,expected_fragment", [
    ("", "numeric"),
    ("   ", "numeric"),
    ("abc", "numeric"),
    ("12abc", "numeric"),
    ("$100", "numeric"),
    ("1,000", "numeric"),
    ("NaN", "numeric"),
    ("sNaN", "numeric"),
    ("Infinity", "numeric"),
    ("-Infinity", "numeric"),
    ("None", "numeric"),
    ("0", "greater than zero"),
    ("0.00", "greater than zero"),
    ("-0.00", "greater than zero"),
    ("-5", "greater than zero"),
    ("0.001", "Minimum"),
    ("0.004", "Minimum"),
    ("0.005", "Minimum"),          # half-even rounds 0.005 down to 0.00
    ("1e999", "too large"),
    ("1" * 30, "too large"),
])
def test_parse_positive_amount_rejections(raw_text, expected_fragment):
    value, error = parse_positive_amount(raw_text)
    assert value is None
    assert expected_fragment.lower() in error.lower()


def test_parse_positive_amount_none_input():
    value, error = parse_positive_amount(None)
    assert value is None and "numeric" in error.lower()


@pytest.mark.parametrize("raw_text,expected_value", [
    ("100", "100.00"),
    ("0.01", "0.01"),
    (".5", "0.50"),
    ("+5", "5.00"),
    ("007", "7.00"),
    ("1_000", "1000.00"),          # Python Decimal accepts underscores
    ("  100  ", "100.00"),
    ("1e3", "1000.00"),
    ("1.", "1.00"),
    ("0.006", "0.01"),
    ("9999.999", "10000.00"),      # quantizes up to the cap
])
def test_parse_positive_amount_accepts(raw_text, expected_value):
    value, error = parse_positive_amount(raw_text)
    assert error is None
    assert value == Decimal(expected_value)


def test_parse_positive_amount_limit_boundary():
    value, error = parse_positive_amount("10000.00", maximum=MAX_TRANSACTION_AMOUNT)
    assert value == Decimal("10000.00") and error is None
    value, error = parse_positive_amount("10000.005", maximum=MAX_TRANSACTION_AMOUNT)
    assert value == Decimal("10000.00") and error is None  # half-even down
    value, error = parse_positive_amount("10000.006", maximum=MAX_TRANSACTION_AMOUNT)
    assert value is None and "maximum" in error.lower()
    value, error = parse_positive_amount("10000.01", maximum=MAX_TRANSACTION_AMOUNT)
    assert value is None and "maximum" in error.lower()


def test_unicode_digits_do_not_crash():
    """Edge: a unicode-digit amount either parses or is rejected - never raises."""
    value, error = parse_positive_amount("\u0661\u0662\u0663")  # Arabic-Indic 123
    assert (value is None) or (value == Decimal("123.00"))


def test_process_transaction_none_amount_is_handled(john):
    succeeded, message, _ = john.service.process_transaction(1000, "Deposit", None)
    assert succeeded is False
    assert "amount" in message.lower()


def test_process_transaction_invalid_type(john):
    succeeded, message, customer = john.service.process_transaction(1000, "Transfer", "10")
    assert succeeded is False
    assert message == "Select Deposit or Withdrawal first"
    assert customer is not None


@pytest.mark.parametrize("raw_id", ["abc", "1000 OR 1=1", "", None,
                                    "9" * 40, "1000.5"])
def test_lookup_account_non_numeric_is_none(john, raw_id):
    assert john.service.lookup_account(raw_id) is None


# =========================================================================
# E. Decimal money precision (no float drift)
# =========================================================================
def test_money_subtraction_is_exact():
    customer = make_customer(current_balance="0.30")
    assert customer.withdraw(Decimal("0.10"))[0]
    assert customer.withdraw(Decimal("0.10"))[0]
    assert customer.current_balance == Decimal("0.10")


def test_money_many_pennies():
    customer = make_customer(current_balance="0.00")
    for _ in range(100):
        assert customer.deposit(Decimal("0.01"))[0]
    assert customer.current_balance == Decimal("1.00")


def test_money_float_noise_is_quantized():
    assert as_money(0.1 + 0.2) == Decimal("0.30")


def test_balances_are_decimal_not_float(bank):
    bank.service.create_account("John", "A", "Doe", "500")
    balance = bank.service.lookup_account(1000).current_balance
    assert isinstance(balance, Decimal)
    assert not isinstance(balance, float)


def test_random_sequence_invariant(bank):
    bank.service.create_account("John", "A", "Doe", "500")
    expected_balance = Decimal("500.00")
    operations = [("Deposit", "100"), ("Withdrawal", "50"), ("Deposit", "0.10"),
                  ("Withdrawal", "25.25"), ("Deposit", "9999.99")]
    for transaction_type, amount_text in operations:
        succeeded, _message, _customer = bank.service.process_transaction(
            1000, transaction_type, amount_text)
        assert succeeded
        if transaction_type == "Deposit":
            expected_balance += as_money(amount_text)
        else:
            expected_balance -= as_money(amount_text)
    assert bank.service.lookup_account(1000).current_balance == expected_balance
    assert stored_balance(bank, 1000) == expected_balance


# =========================================================================
# F. Race conditions / rapid consecutive requests
# =========================================================================
def test_sequential_double_withdraw_no_overdraft(john):
    assert john.service.process_transaction(1000, "Withdrawal", "400")[0] is True
    succeeded, message, _ = john.service.process_transaction(1000, "Withdrawal", "400")
    assert succeeded is False and "insufficient" in message.lower()
    assert stored_balance(john, 1000) == Decimal("100.00")


def test_stale_controller_double_withdraw(john):
    """Two controllers loaded at $500; the second re-reads and is rejected."""
    first = BankFormController(john.service, clock=john.clock)
    second = BankFormController(john.service, clock=john.clock)
    first.load_customer(john.service.lookup_account(1000))
    second.load_customer(john.service.lookup_account(1000))  # both saw 500
    first.state.transaction_type = "Withdrawal"
    first.state.transaction_amount = "400"
    assert first.update_transaction().error is None
    second.state.transaction_type = "Withdrawal"
    second.state.transaction_amount = "400"
    update = second.update_transaction()
    assert update.error is not None and "insufficient" in update.error.lower()
    assert stored_balance(john, 1000) == Decimal("100.00")


def test_two_threads_do_not_lose_a_withdrawal(make_service):
    """Two threads withdraw $100 from $500 -> exactly $300, not $400."""
    store = StubAccountStore()
    service = make_service(store)
    barrier = threading.Barrier(2)
    results = []

    def worker():
        barrier.wait()
        results.append(service.process_transaction(1000, "Withdrawal", "100"))

    threads = [threading.Thread(target=worker) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=10)
    assert all(result[0] for result in results)
    assert store.find_account(1000).current_balance == Decimal("300.00")


def test_concurrent_withdrawals_never_overdraft(make_service):
    """Ten concurrent $100 withdrawals of a $500 balance: exactly five succeed."""
    store = StubAccountStore()
    service = make_service(store)
    barrier = threading.Barrier(10)
    results = []

    def worker():
        barrier.wait()
        results.append(service.process_transaction(1000, "Withdrawal", "100")[0])

    threads = [threading.Thread(target=worker) for _ in range(10)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=15)
    assert store.find_account(1000).current_balance == Decimal("0.00")
    assert sum(1 for succeeded in results if succeeded) == 5


def test_db_concurrent_withdrawals_no_lost_update(db_store_factory, tmp_path):
    """DB: two connections withdraw concurrently; FOR UPDATE prevents a lost update."""
    shared_table = f"customers_race_{os.getpid()}"
    store_a = db_store_factory(table_name=shared_table)
    store_b = db_store_factory(table_name=shared_table)
    store_a.add_customer(1000, "Doe", "John", "A", DEFAULT_ADDRESS, "500.00")
    service_a = BankService(store_a, TransactionLog(tmp_path / "a.txt", clock=FakeClock()),
                            snapshot_path=tmp_path / "a_balances.txt")
    service_b = BankService(store_b, TransactionLog(tmp_path / "b.txt", clock=FakeClock()),
                            snapshot_path=tmp_path / "b_balances.txt")
    barrier = threading.Barrier(2)
    results = []

    def worker(service):
        barrier.wait()
        results.append(service.process_transaction(1000, "Withdrawal", "100"))

    threads = [threading.Thread(target=worker, args=(service_a,)),
               threading.Thread(target=worker, args=(service_b,))]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)
    assert all(result[0] for result in results)
    assert store_a.find_account(1000).current_balance == Decimal("300.00")
