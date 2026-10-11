# CIT 244 - Week 7 - SimpleBankOrderly on the Web

**Student:** park (jones park)  
**Project:** SimpleBankOrderly - a tkinter banking app that now also has a Flask web interface  
**Course:** CIT 244 - Python II (Fall 2026), week 7  
**Versions covered:** 1.8.0 -> 1.9.0  
**Date:** 2026-10-11  
**Environment:** NixOS, MySQL 8.4 (socket auth as `jar`), Python 3.13, Flask 3.1, pytest.

Note: I wrote this up in Markdown and exported it to PDF instead of using CherryTree this week. That was on purpose, so the write-up lives in the repo next to the code.

---

## Table of Contents

1. [Overview](#1-overview)
2. [Code Review (v1.9.0)](#2-code-review-v190)
   - [2.1 Account deletion](#21-account-deletion)
   - [2.2 Balance snapshot](#22-balance-snapshot)
   - [2.3 The Flask web interface](#23-the-flask-web-interface)
   - [2.4 Edit account](#24-edit-account)
   - [2.5 Gruvbox for the web pages](#25-gruvbox-for-the-web-pages)
   - [2.6 The duplicated TIMESTAMP_FORMAT](#26-the-duplicated-timestamp_format)
3. [My Thoughts and Prompt Timeline](#3-my-thoughts-and-prompt-timeline)
   - [3.1 Account deletion](#31-account-deletion)
   - [3.2 Balance snapshot](#32-balance-snapshot)
   - [3.3 The Flask interface](#33-the-flask-interface)
   - [3.4 Edit account](#34-edit-account)
   - [3.5 Gruvbox for the web pages](#35-gruvbox-for-the-web-pages)
   - [3.6 The duplicated TIMESTAMP_FORMAT](#36-the-duplicated-timestamp_format)
   - [3.7 Other notes](#37-other-notes)
4. [Screenshots and Testing (chronological)](#4-screenshots-and-testing-chronological)
5. [Test Results Summary](#5-test-results-summary)
6. [Limitations and Reflection](#6-limitations-and-reflection)
7. [Appendix](#7-appendix)

---

## 1. Overview

This week I put a Flask web interface on top of the week 6 MySQL version of SimpleBankOrderly. The web app uses the same `BankService` as the tkinter app, so the business rules only exist in one place (it skips `bank_controller.py`, see 2.3). To get there I added account deletion, a `balances.txt` snapshot file for recovering if the database goes down, the web pages themselves (create, search, view, edit, delete), a Gruvbox theme for those pages so they match the desktop app, and a fix for a timestamp format constant that was defined in two places. The test suite went from 163 to 176 passing tests.

---

## 2. Code Review (v1.9.0)

The layering is the same as week 6. The web app is just a second front end on the same service:

```
customer.py         -> domain: Customer + validators + money rules
bank_store.py       -> file persistence + BankService (now also writes the snapshot)
db_store.py         -> MySQL persistence (MySqlAccountStore) + DB-first factory
storage_errors.py   -> StorageError / ConnectionLostError
balance_snapshot.py -> writes balances.txt (new)
theme.py            -> palette registry (Gruvbox / Cloud Blue)
bank_controller.py  -> headless form state + button logic for the tkinter app
bank_gui.py         -> tkinter view over the controller
app.py              -> Flask view over BankService (new)
```

### 2.1 Account deletion

**Update:** `bank_store.py`, `db_store.py`, `customer.py`, `bank_gui.py`.

Deletion needed a method with the same name in each layer:

- `AccountStore.delete_account(account_number)` (file store) takes the same lock `apply_transaction` uses, loads all the accounts, drops the matching one, and rewrites the file. If the number isn't there it raises `StorageError("Account ID not found")`.
- `MySqlAccountStore.delete_account(account_number)` runs a parameterised `DELETE FROM {table} WHERE account_number = %s` through `_execute_with_retry`, like the other writes, so MySQL errors come out as `StorageError`.
- `BankService.delete_account(account_number)` looks the account up, saves its balance, deletes it, then writes a `DELETE` line to `transactions.txt` with that balance. It returns `(success, message)`.

My first version of the request said to add `"DELETE"` to `TRANSACTION_TYPES`. That would have broken things. `TRANSACTION_TYPES` is what builds the Deposit/Withdrawal radio buttons in the GUI, and it is also what `process_transaction` checks. Anything that isn't a deposit falls into the withdrawal branch. So adding it would have put a third radio button in the GUI and let a "DELETE" transaction run as a withdrawal. This was caught while planning, before any code was written. I used a separate constant instead, `DELETE_TRANSACTION_TYPE = "DELETE"`, and left `TRANSACTION_TYPES` alone.

In the tkinter app I also renamed the Customer Lookup window to "Accounts" and gave it a Delete button (with a confirm prompt) so I could try deleting quickly.

### 2.2 Balance snapshot

**New file:** `balance_snapshot.py`. **Update:** `bank_store.py`, `customer.py`, `db_store.py`.

`export_balance_snapshot(account_store, snapshot_path, clock)` reads every account and writes one line per account:

```
account_number,first_name,last_name,balance,snapshot_timestamp
```

The professor asked what we would need if the database went down. `transactions.txt` already has every transaction, and now `balances.txt` has the last known balance for every account. `BankService` rewrites it after each successful create, transaction and delete through `_refresh_balance_snapshot()`. Errors inside that method are swallowed, so a failed snapshot can't turn a successful transaction into a failure. The path and the clock are passed in so the tests can write to a temp folder and use a fixed time.

Two things came up while building it:

- **Import cycle.** `bank_store.py` imports `balance_snapshot.py`, so the snapshot module couldn't import anything from `bank_store.py`. The timestamp format lived in `bank_store.py` at the time, so the snapshot module got its own copy. See 2.6 for how that got cleaned up.
- **A hang in the MySQL tests.** With autocommit off, the snapshot's read left a transaction open, which held a lock and blocked `DROP TABLE` in the test cleanup (two connections to the same table). I fixed it by calling `commit()` after the SELECT in `read_all_accounts`, `find_account` and `next_account_number`.

### 2.3 The Flask web interface

**New files:** `app.py`, `templates/` (`base`, `accounts`, `search`, `account_new`, `account_detail`), `test_app.py`. **Update:** `shell.nix` (Flask), `.gitignore`.

`create_app(bank_service=None)` builds the app. If you pass it a service it uses that (the tests pass in an in-memory store), otherwise it builds the normal MySQL-first service. The first seven routes:

| Route | What it does |
|-------|--------------|
| `GET /` | list every account alphabetically, with a search box |
| `GET /search?q=` | ranked search, shows all matches |
| `GET /accounts/new` | create form |
| `POST /accounts/new` | create the account, show errors on the form if validation fails |
| `GET /accounts/<id>` | detail page with deposit/withdraw form, history and delete button |
| `POST /accounts/<id>/transaction` | apply a deposit or withdrawal |
| `POST /accounts/<id>/delete` | delete the account, back to the list |

**Calling `BankService` directly.** The routes don't go through `bank_controller.py`. The controller mostly keeps form state for the desktop window, and a web request doesn't need that. The validation and money rules are already in `customer.py` and `bank_store.py`, so calling the service directly doesn't copy any logic.

**Plan audit.** Before building it I had the plan audited by a second model. What it found and what happened to each item:

| Finding | What I did |
|---------|------------|
| the dev server is threaded but the app shares one MySQL connection | fixed: `app.run(..., threaded=False)` |
| `balances.txt` and `transactions.txt` are runtime files, not source | fixed: added to `.gitignore` |
| with `debug=True` the reloader opens the connection twice and nothing closes it | fixed: an `atexit` hook closes the store when the app built it itself |
| browser-side `required` / `type="number"` stops bad input before the server sees it | fixed: `novalidate` on the forms, so errors come from the service |
| `account_type` is never saved, so it always reads back as Checking | left alone, listed in section 6 |
| no CSRF protection or login, dev secret key | left alone, listed in section 6 |
| if MySQL dies after startup the list and search show up empty instead of an error | left alone, listed in section 6 |

### 2.4 Edit account

**New file:** `templates/edit.html`. **Update:** `app.py`, `templates/account_detail.html`.

`BankService.update_account()` already existed and the tkinter Update Account button uses it, but the web app had no route for it. `GET /accounts/<id>/edit` shows a form filled in with the current first, middle and last name and address. There is no balance field because `update_account` doesn't change balances. `POST /accounts/<id>/edit` calls the service. On success it flashes the message and goes back to the detail page, and on failure it shows the form again with the error on it. On the detail page the old "Danger zone" heading became "Manage", with Edit Account next to Delete Account.

### 2.5 Gruvbox for the web pages

**Update:** `templates/base.html`.

`base.html` now has a `<style>` block with CSS variables that use the exact hex values from `THEMES["Gruvbox"]` in `theme.py`. The nav, tables, inputs, buttons and flash messages all use those variables. For example the page background is `base` (`#282828`), the header and table header are `pane` (`#1d2021`), buttons are `surface_accent`, links are `select_bg`, and flash messages use `success` and `error`. No JavaScript and no separate stylesheet. No routes were touched.

### 2.6 The duplicated TIMESTAMP_FORMAT

**Update:** `customer.py`, `bank_store.py`, `balance_snapshot.py`.

`TIMESTAMP_FORMAT` was defined in `bank_store.py`, and `balance_snapshot.py` had its own `SNAPSHOT_TIMESTAMP_FORMAT` with the same string. They matched, but nothing made them keep matching. If someone changed one, `transactions.txt` and `balances.txt` would quietly end up with different timestamp formats.

I moved the one definition into `customer.py`, which both files already import. `bank_store.py` now imports it from there, and since `bank_controller.py` imports it from `bank_store.py`, that file didn't need to change. `balance_snapshot.py` imports it directly and the second constant is gone. No function signatures changed.

---

## 3. My Thoughts and Prompt Timeline

This section is my thinking for each feature, in the order I did them. The full prompts and responses are in `docjar/notebin/wk7/prompts.md`.

### 3.1 Account deletion

I knew the web app needed a way to delete accounts, but it had to fit how the stores and the service were already set up. So I asked for it in all three layers and told the model not to change any existing behavior. When it came back it pointed out that my idea of adding DELETE to `TRANSACTION_TYPES` would add a bogus radio button and let a transaction call pass as a deletion. I hadn't thought of that, so it became its own constant. I also wanted to try deleting quickly, so I added a delete option to the lookup window and renamed it Accounts.

### 3.2 Balance snapshot

The professor said to think about what we would need if the database goes down. I already log every transaction with the balance, so I asked for a small module that writes the current balance of every account to `balances.txt`, refreshed after every create, transaction and delete. It couldn't import `bank_store.py` without a circular import, so the model copied the timestamp format into the new file. I went with that at the time, and it came back later (3.6).

### 3.3 The Flask interface

The overall goal this week was a Flask interface. I wanted it to use `BankService` as it is, so I wasn't keeping two copies of the rules. I had a plan written first and then had a second model audit it before anything got built. It found real problems (the threaded server with one MySQL connection, the files that should be in `.gitignore`, the reloader, and the browser validation getting in the way), so I fixed those before testing.

The professor wanted a search that returns every match and not just the first one. I tested that with two accounts that share a last name (the Reyes search in section 4), and I put the whole manual checklist into `test_app.py` so it runs every time.

The reloader leak was still there after the first pass. I asked for either `use_reloader=False` or an `atexit` hook and had it tell me which it would pick before writing anything. It picked `atexit`, because turning the reloader off only stops the connection from being opened twice and doesn't close it. That is the one I used, and it works.

### 3.4 Edit account

Once the web app worked I noticed there was no way to edit an account, even though `update_account()` already existed and the desktop app uses it. Editing isn't in the assignment details, but the professor said something along the lines of a bare minimum and never mentioned a maximum, so I added it.

### 3.5 Gruvbox for the web pages

I wanted the web pages to look like the desktop app for my portfolio screenshots, so I asked for the same Gruvbox colors from `theme.py` as CSS variables. I kept it simple on purpose, with no JavaScript and no outside stylesheet, and told it not to touch any route logic.

### 3.6 The duplicated TIMESTAMP_FORMAT

Reviewing the code I noticed the model had copied `TIMESTAMP_FORMAT` into `balance_snapshot.py` to avoid the circular import. The two matched, but only by luck. I sent a prompt to fix it, and it worked out what imports what, saw that `customer.py` is imported by both files and imports neither, and put the single definition there. The tests still pass and it didn't need to change `bank_controller.py`.

### 3.7 Other notes

- `account_type` is still cosmetic and I'm not sure what to do with it yet.
- The web routes have no CSRF protection or login, which I'm treating the same way as the other limitations from week 6.
- The reloader leak I mentioned in 3.3 is fixed now.

---

## 4. Screenshots and Testing (chronological)

**Tests:** `176/176 passed` (the 163 from week 6, plus 4 for deletion and the snapshot, plus 9 for the web routes).

**Update:** Flask interface, account deletion, `balances.txt` snapshot, edit route, Gruvbox web theme, single `TIMESTAMP_FORMAT`.

The edit form, the update message and the detail page screenshots were taken before I added the Gruvbox styling, so they show the original light theme.

![Account list with the Gruvbox theme](images/gruvbox-theming.png)

*The account list with the Gruvbox colors from `theme.py`. It is the same palette the tkinter app uses, so the two look like one product.*

![Edit form for account 1000](images/edit%20account%20page.png)

*The edit page for account 1000, filled in with the current first, middle and last name and the address. There is no balance field because `update_account` doesn't change balances. This is the web version of the desktop Update Account button.*

![Message after saving an edit](images/account_change%20works.png)

*After saving, the app goes back to the account page and shows "Account 1000 updated for John b Doe". The edit went through `BankService.update_account`, the same call the desktop app makes.*

![Account detail page](images/yet%20another%20edit%20of%20the%20webapp.png)

*The account page for 1000 with the deposit/withdraw form, the history table from `transactions.txt`, and the Manage buttons (Edit Account and Delete Account). The history table is where the audit log shows up in the browser.*

![Search for Reyes](images/two%20people%20with%20same%20lastname%20showing%20up%20in%20search.png)

*Searching for the last name "Reyes" returns two different accounts, Bob Reyes (1005) and Ambla Reyes (1006), both with a match score of 80. It shows every match instead of stopping at the first one, which is the test the professor asked for.*

![Two accounts with the same name](images/two%20accounts%20with%20the%20same%20name%20etc.png)

*Extra: two accounts created with the same name (1003 and 1004). They get separate account numbers, so the number is what identifies an account and the name doesn't.*

I didn't take screenshots of the delete flow or of `balances.txt`. Both are covered by tests 5 and 6 in `test_app.py` (delete removes the account and writes a `DELETE` line to the log, and the snapshot has one correct line for the remaining account).

---

## 5. Test Results Summary

`176 passed` in 0.81s.

| Version | Suite | Result |
|---------|-------|--------|
| 1.8.0 | `pytest` (test_bank.py + test_audit.py) | 163 passed |
| 1.9.0 | `pytest` (test_bank.py + test_audit.py + test_app.py) | 176 passed |

What the 13 new tests cover:

| Area | Example | Result |
|------|---------|--------|
| Web routes (`test_app.py`) | create two accounts with the same last name; search returns both; deposit shows the new balance; over-balance withdrawal is rejected and the balance stays the same; delete removes the account from the list and search and logs `DELETE`; `balances.txt` has the right line for the remaining account | PASS |
| Edit (`test_app.py`) | GET fills in the current values; POST saves and goes back to the detail page; a bad name shows the error on the form (400) and nothing changes | PASS |
| Deletion (`test_bank.py`) | service removes the account and writes the `DELETE` line; deleting a missing account returns a message; the Accounts dialog delete | PASS |
| Snapshot (`test_bank.py`) | `balances.txt` follows create, transaction and delete, with a fixed timestamp from the test clock | PASS |

---

## 6. Limitations and Reflection

**What worked well**

- Reusing `BankService` meant the web side needed no new business logic. Deletion, validation, the transaction log and the snapshot all worked in the browser as soon as the routes existed.
- Having the plan audited before building caught the threading problem, the reloader leak, the `.gitignore` files and the browser validation before there was any code to undo.
- The logic gets built quickly, even the complicated parts. The technology is moving fast.

**Limitations I am aware of**

- `account_type` is not saved to the database or the file, so it always shows as Checking. The select on the create form doesn't do anything yet.
- The web routes have no CSRF protection or login, and the secret key is a development default. Anyone who can reach the app can delete accounts. That is fine on localhost for this class but it isn't something to put on a network.
- The dev server runs single-threaded on purpose, because the app shares one MySQL connection.
- If MySQL goes down after the app has started, the account list and search show up empty instead of an error message.
- `balances.txt` and `transactions.txt` are on the same machine as the app. They help if the database dies but not if the whole machine does.

**AI / model log**

I used DeepSeek V4 Pro to make the plans and write the logic, and DeepSeek V4 Flash to review and audit the plans. A local Qwen model did the Gruvbox theme and some of the smaller adjustments. A separate Claude session checked the finished implementation against the actual code afterwards.

**My reflection**

Reviewing AI-written code is harder than I expected. Even when I read all of it, I can't do it as quickly as the model writes it, and it makes small inconsistencies like the duplicated `TIMESTAMP_FORMAT`. I'm for agentic coding. I'm just not sold on how well it holds up over time, because I (and other people) will slowly lose track of what is actually in the code. Right now I mostly follow it, but it is hard to keep up with these models.

**What I would do differently**

- Check for constants and functions that already exist before the code is written, so something like `TIMESTAMP_FORMAT` gets caught in the plan and not after.
- Decide what to do with `account_type` (save it, or remove it).
- Add CSRF protection and a login if the web app was ever used outside localhost.

---

## 7. Appendix

### 7.1 Condensed pytest output

```
$ nix-shell --run "python3 -m pytest -q"
........................................................................ [ 40%]
........................................................................ [ 81%]
................................                                         [100%]
176 passed in 0.81s
```

A few of the verbose lines (the full log is in `results.md`):

```
test_app.py::test_2_search_returns_all_matches_for_shared_last_name PASSED
test_app.py::test_4_withdrawal_larger_than_balance_is_rejected PASSED
test_app.py::test_5_delete_removes_account_and_logs_delete PASSED
test_app.py::test_6_snapshot_reflects_remaining_accounts PASSED
test_app.py::test_edit_post_invalid_name_renders_inline_error PASSED
test_bank.py::test_65_balance_snapshot_mirrors_accounts PASSED
test_bank.py::test_66_delete_account_removes_and_logs PASSED
test_audit.py::test_db_concurrent_withdrawals_no_lost_update PASSED
```

### 7.2 Problems seen while testing (and the fixes)

| Test / symptom | What went wrong | Fix |
|----------------------------------|------------------------------------|------------------------------|
| full suite hung at the end of `test_db_concurrent_withdrawals_no_lost_update` | the snapshot's read left a transaction open on MySQL, which blocked `DROP TABLE` in the cleanup | `commit()` after the SELECT in `read_all_accounts`, `find_account`, `next_account_number` |
| `test_65_balance_snapshot_mirrors_accounts` | the snapshot had the real time instead of the fixed test time | the `bank` fixture passes its test clock into `BankService` |

### 7.3 Files touched (v1.9.0)

```
app.py               new     Flask app: create_app(), 9 routes, atexit close
balance_snapshot.py  new     writes balances.txt
templates/           new     base, accounts, search, account_new, account_detail, edit
test_app.py          new     9 tests for the web routes (6 checklist + 3 edit)
customer.py          update  3 new constants (incl. TIMESTAMP_FORMAT)
bank_store.py        update  delete_account, snapshot refresh, imports TIMESTAMP_FORMAT
db_store.py          update  delete_account; reads commit after the SELECT
bank_gui.py          update  Accounts rename + delete button in the lookup window
bank_test_helpers.py update  StubAccountStore.delete_account
conftest.py          update  snapshot path and test clock passed to BankService
test_bank.py         update  tests 65-68
test_audit.py        update  snapshot path passed to BankService
shell.nix            update  python3Packages.flask, wapp alias
.gitignore           update  balances.txt, transactions.txt
results.md           update  v1.9.0 run table (176/176)
```
