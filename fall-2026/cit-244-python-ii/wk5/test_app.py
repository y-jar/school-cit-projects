"""
SimpleBankOrderly - Flask web interface tests (week 7).
Version: 1.9.0

Automates the manual checklist the professor asked us to verify:
    1. create two accounts sharing a last name
    2. search by that last name returns BOTH accounts (not just the first)
    3. a deposit shows up as the new balance on the detail page
    4. a withdrawal larger than the balance is rejected (balance unchanged)
    5. a delete removes the account from the list/search and appends a
       DELETE line to the transaction log
    6. balances.txt exists and holds one line per remaining account with the
       correct current balance

Every test drives the real Flask routes through the test client over an
in-memory StubAccountStore (no MySQL, no display), with a frozen clock so
the log/snapshot timestamps are deterministic - the same isolation style as
test_bank.py.
"""

__version__ = "1.9.0"

from dataclasses import dataclass
from decimal import Decimal

import pytest

from bank_store import BankService, TransactionLog
from bank_test_helpers import FakeClock, StubAccountStore, read_file_lines

# The shared last name both checklist accounts use.
SHARED_LAST_NAME = "Smith"


@dataclass
class WebHarness:
    """Everything a test needs: the HTTP client + the service it wraps."""

    client: object
    service: object
    snapshot_path: object
    log_path: object


@pytest.fixture
def web(tmp_path):
    """A Flask app over an empty in-memory store, isolated in tmp_path."""
    pytest.importorskip("flask")
    from app import create_app  # deferred so collection works without Flask

    clock = FakeClock()
    store = StubAccountStore(customers=[])
    log_path = tmp_path / "transactions.txt"
    snapshot_path = tmp_path / "balances.txt"
    service = BankService(store, TransactionLog(log_path, clock=clock),
                          clock=clock, snapshot_path=snapshot_path)
    app = create_app(bank_service=service)
    app.config["TESTING"] = True
    return WebHarness(client=app.test_client(), service=service,
                      snapshot_path=snapshot_path, log_path=log_path)


def _create_account(client, first_name, last_name, deposit, middle_name=""):
    """POST /accounts/new for one account, following the redirect to the list."""
    return client.post("/accounts/new", data={
        "first_name": first_name,
        "middle_name": middle_name,
        "last_name": last_name,
        "account_type": "Checking",
        "initial_deposit": deposit,
    }, follow_redirects=True)


def _create_two_smiths(web):
    """Checklist step 1: John Smith ($500) -> #1000, Ann Smith ($300) -> #1001."""
    _create_account(web.client, "John", SHARED_LAST_NAME, "500")
    _create_account(web.client, "Ann", SHARED_LAST_NAME, "300")


def test_1_create_two_accounts_same_last_name(web):
    """Step 1: two accounts share a last name; both exist with the right IDs."""
    _create_two_smiths(web)

    assert web.service.lookup_account(1000).full_name == "John Smith"
    assert web.service.lookup_account(1001).full_name == "Ann Smith"
    assert web.service.lookup_account(1000).last_name == SHARED_LAST_NAME
    assert web.service.lookup_account(1001).last_name == SHARED_LAST_NAME

    index_body = web.client.get("/").get_data(as_text=True)
    assert "1000" in index_body and "1001" in index_body


def test_2_search_returns_all_matches_for_shared_last_name(web):
    """Step 2: /search?q=<last name> renders BOTH matching account numbers."""
    _create_two_smiths(web)

    search_body = web.client.get(
        "/search", query_string={"q": SHARED_LAST_NAME}).get_data(as_text=True)

    assert "1000" in search_body
    assert "1001" in search_body


def test_3_deposit_updates_detail_balance(web):
    """Step 3: depositing $100 into #1000 shows $600.00 on its detail page."""
    _create_account(web.client, "John", SHARED_LAST_NAME, "500")

    detail_body = web.client.post(
        "/accounts/1000/transaction",
        data={"transaction_type": "Deposit", "amount": "100"},
        follow_redirects=True).get_data(as_text=True)

    assert "$600.00" in detail_body
    assert web.service.lookup_account(1000).current_balance == Decimal("600.00")


def test_4_withdrawal_larger_than_balance_is_rejected(web):
    """Step 4: withdrawing more than the balance is refused; balance unchanged."""
    _create_account(web.client, "John", SHARED_LAST_NAME, "500")

    detail_body = web.client.post(
        "/accounts/1000/transaction",
        data={"transaction_type": "Withdrawal", "amount": "1000"},
        follow_redirects=True).get_data(as_text=True)

    assert "insufficient" in detail_body.lower()
    assert "$500.00" in detail_body
    assert web.service.lookup_account(1000).current_balance == Decimal("500.00")


def test_5_delete_removes_account_and_logs_delete(web):
    """Step 5: deleting #1001 removes it from list/search and logs a DELETE."""
    _create_two_smiths(web)

    web.client.post("/accounts/1001/delete", follow_redirects=True)

    # Fresh requests (no leftover flash) must no longer show the deleted account.
    index_body = web.client.get("/").get_data(as_text=True)
    assert "1000" in index_body
    assert "1001" not in index_body

    search_body = web.client.get(
        "/search", query_string={"q": SHARED_LAST_NAME}).get_data(as_text=True)
    assert "1000" in search_body
    assert "1001" not in search_body

    delete_line = read_file_lines(web.log_path)[-1]
    assert delete_line.split(",")[:4] == ["1001", "300.00", "DELETE", "300.00"]


def test_6_snapshot_reflects_remaining_accounts(web):
    """Step 6: balances.txt holds one correct line for every remaining account."""
    _create_two_smiths(web)
    web.client.post("/accounts/1000/transaction",
                    data={"transaction_type": "Deposit", "amount": "100"},
                    follow_redirects=True)
    web.client.post("/accounts/1001/delete", follow_redirects=True)

    assert web.snapshot_path.exists()
    snapshot_lines = read_file_lines(web.snapshot_path)

    # John Smith (#1000) is the sole survivor, at $600.00 after his deposit.
    assert len(snapshot_lines) == 1
    assert snapshot_lines[0].split(",")[:4] == ["1000", "John", SHARED_LAST_NAME,
                                                "600.00"]


def test_edit_get_prefills_identity_fields(web):
    """GET /accounts/<id>/edit shows the account's current names + address."""
    _create_account(web.client, "John", SHARED_LAST_NAME, "500")

    body = web.client.get("/accounts/1000/edit").get_data(as_text=True)

    assert "Edit Account 1000" in body
    assert 'value="John"' in body
    assert 'value="Smith"' in body


def test_edit_post_updates_and_redirects(web):
    """POST /accounts/<id>/edit updates names and lands back on the detail page."""
    _create_account(web.client, "John", SHARED_LAST_NAME, "500")

    detail_body = web.client.post(
        "/accounts/1000/edit",
        data={"first_name": "Jonathan", "middle_name": "A",
              "last_name": "Smith", "address": "1 Main St"},
        follow_redirects=True).get_data(as_text=True)

    assert "Jonathan" in detail_body
    assert web.service.lookup_account(1000).first_name == "Jonathan"
    assert web.service.lookup_account(1000).address == "1 Main St"


def test_edit_post_invalid_name_renders_inline_error(web):
    """POST /accounts/<id>/edit with a bad name re-renders the form inline."""
    _create_account(web.client, "John", SHARED_LAST_NAME, "500")

    response = web.client.post(
        "/accounts/1000/edit",
        data={"first_name": "J0hn", "middle_name": "",
              "last_name": "Smith", "address": ""})

    assert response.status_code == 400
    assert "letters only" in response.get_data(as_text=True)
    assert web.service.lookup_account(1000).first_name == "John"  # unchanged
