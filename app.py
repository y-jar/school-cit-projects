"""
SimpleBankOrderly - Flask web interface (week 7).
Version: 1.9.0

A thin HTTP view over the SAME BankService the tkinter GUI uses
(bank_gui.py). No business logic lives here: validation, money math, and
storage all stay in customer.py / bank_store.py / db_store.py, so the web
and desktop front ends can never drift apart.

Routes:
    GET  /                          -> account list + search box
    GET  /search?q=...              -> ranked search, ALL matches
    GET  /accounts/new              -> create form
    POST /accounts/new              -> create (errors rendered inline)
    GET  /accounts/<id>             -> detail + deposit/withdraw + delete
    GET  /accounts/<id>/edit        -> edit identity fields form (pre-filled)
    POST /accounts/<id>/edit        -> update identity fields (inline errors)
    POST /accounts/<id>/transaction -> apply a deposit or withdrawal
    POST /accounts/<id>/delete      -> delete, redirect to the list

NOTABLE: create_app() is a factory so tests or alternate front ends can
inject a ready BankService; with no argument it builds the DB-first service
(MySQL when reachable, file-backed fallback), exactly like bank_gui.py.

Limitations (documented, acceptable for local coursework):
    - the dev server runs single-threaded so the one MySQL connection the
      store owns is never shared across threads;
    - no CSRF tokens, no authentication, a dev-only secret key.
"""

__version__ = "1.9.0"

import atexit
import os

from flask import Flask, flash, redirect, render_template, request, url_for

from bank_store import STORAGE_ERROR_MESSAGE, BankService
from customer import (ACCOUNT_TYPES, DEFAULT_ACCOUNT_TYPE, DEFAULT_ADDRESS,
                      TRANSACTION_TYPES)
from storage_errors import StorageError

# HTTP status returned when a form fails validation and is re-rendered.
VALIDATION_ERROR_STATUS = 400


def build_bank_service():
    """The ONE wiring point: MySQL-first, file-backed fallback.

    Swap this for any pre-built BankService (e.g. a file-backed one) without
    touching the routes - they only ever talk to the interface.
    """
    from db_store import build_default_account_store  # local import: no cycle
    return BankService(build_default_account_store())


def _close_store_on_exit(service):
    """Close a store's DB connection at interpreter exit (best-effort).

    NOTABLE: the file-backed AccountStore has no close(), and a test-injected
    service is never registered here, so this is safe in both cases.
    """
    store = getattr(service, "account_store", None)
    close = getattr(store, "close", None)
    if callable(close):
        close()


def create_app(bank_service=None):
    app = Flask(__name__)
    # NOTABLE: a real secret only matters once sessions/CSRF are added; this
    # default is for local development. Set BANK_WEB_SECRET to override.
    app.secret_key = os.environ.get("BANK_WEB_SECRET", "dev-only-change-me")
    service = bank_service or build_bank_service()

    # NOTABLE: only when WE built the service (not a test-injected one) do we
    # own its DB connection, so only then register the close-on-exit hook.
    if bank_service is None:
        atexit.register(_close_store_on_exit, service)

    @app.route("/")
    def index():
        """Every account, alphabetical (last, then first)."""
        return render_template("accounts.html",
                               accounts=service.list_accounts_alphabetically())

    @app.route("/search")
    def search():
        """Ranked search - the template renders EVERY match, not just the top."""
        query = request.args.get("q", "").strip()
        matches = service.search_accounts(query) if query else []
        return render_template("search.html", query=query, matches=matches)

    @app.route("/accounts/new")
    def new_account_form():
        """Blank create form (a fresh render after a validation failure
        re-uses this same template with error + form values)."""
        return render_template("account_new.html",
                               account_types=ACCOUNT_TYPES,
                               default_type=DEFAULT_ACCOUNT_TYPE,
                               default_address=DEFAULT_ADDRESS,
                               form={}, error=None)

    @app.route("/accounts/new", methods=["POST"])
    def create_account():
        """Validate + persist; on failure re-render the form with the error."""
        form = {
            "first_name": request.form.get("first_name", ""),
            "middle_name": request.form.get("middle_name", ""),
            "last_name": request.form.get("last_name", ""),
            "address": request.form.get("address", ""),
            "initial_deposit": request.form.get("initial_deposit", ""),
            "account_type": request.form.get("account_type", DEFAULT_ACCOUNT_TYPE),
        }
        customer, message = service.create_account(
            form["first_name"], form["middle_name"], form["last_name"],
            form["initial_deposit"], account_type=form["account_type"],
            address=form["address"])
        if customer is None:
            return render_template("account_new.html",
                                   account_types=ACCOUNT_TYPES,
                                   default_type=DEFAULT_ACCOUNT_TYPE,
                                   default_address=DEFAULT_ADDRESS,
                                   form=form, error=message), VALIDATION_ERROR_STATUS
        flash(message, "success")
        return redirect(url_for("index"))

    @app.route("/accounts/<int:account_id>")
    def account_detail(account_id):
        """One account, its deposit/withdraw form, history, and delete button."""
        try:
            customer = service.lookup_account(account_id)
        except StorageError:
            flash(STORAGE_ERROR_MESSAGE, "error")
            return redirect(url_for("index"))
        if customer is None:
            flash(f"Account {account_id} not found", "error")
            return redirect(url_for("index"))
        return render_template(
            "account_detail.html", customer=customer,
            transaction_types=TRANSACTION_TYPES,
            history=service.get_history(account_id))

    @app.route("/accounts/<int:account_id>/edit")
    def edit_account_form(account_id):
        """Edit form pre-filled with the account's current identity fields."""
        try:
            customer = service.lookup_account(account_id)
        except StorageError:
            flash(STORAGE_ERROR_MESSAGE, "error")
            return redirect(url_for("index"))
        if customer is None:
            flash(f"Account {account_id} not found", "error")
            return redirect(url_for("index"))
        form = {
            "first_name": customer.first_name,
            "middle_name": customer.middle_name,
            "last_name": customer.last_name,
            "address": customer.address,
        }
        return render_template("edit.html", account_number=account_id,
                               form=form, error=None)

    @app.route("/accounts/<int:account_id>/edit", methods=["POST"])
    def edit_account(account_id):
        """Update names + address; on failure re-render the form inline."""
        form = {
            "first_name": request.form.get("first_name", ""),
            "middle_name": request.form.get("middle_name", ""),
            "last_name": request.form.get("last_name", ""),
            "address": request.form.get("address", ""),
        }
        succeeded, message, _updated_customer = service.update_account(
            account_id, form["first_name"], form["middle_name"],
            form["last_name"], form["address"])
        if succeeded:
            flash(message, "success")
            return redirect(url_for("account_detail", account_id=account_id))
        return render_template("edit.html", account_number=account_id,
                               form=form, error=message), VALIDATION_ERROR_STATUS

    @app.route("/accounts/<int:account_id>/transaction", methods=["POST"])
    def apply_transaction(account_id):
        """Deposit or withdraw, then back to the detail page."""
        succeeded, message, _customer = service.process_transaction(
            account_id,
            request.form.get("transaction_type", ""),
            request.form.get("amount", ""))
        flash(message, "success" if succeeded else "error")
        return redirect(url_for("account_detail", account_id=account_id))

    @app.route("/accounts/<int:account_id>/delete", methods=["POST"])
    def delete_account(account_id):
        """Delete the account (audit-logged + snapshot by the service)."""
        succeeded, message = service.delete_account(account_id)
        flash(message, "success" if succeeded else "error")
        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    # Dev server. flask --app app run also works via the create_app factory.
    # threaded=False: the store owns a single MySQL connection that must not be
    # shared across request threads.
    create_app().run(debug=True, threaded=False)
