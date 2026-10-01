# CIT 244 - Week 6 - SimpleBankOrderly with a Database

**Student:** park (jones park)  
**Project:** SimpleBankOrderly - a tkinter banking app  
**Course:** CIT 244 - Python II (Fall 2026), week 6  
**Versions covered:** 1.5.0 -> 1.8.0  
**Date:** 2026-09-30  
**Environment:** NixOS, MySQL 8.4 (socket auth as `jar`), Python 3.13 + tkinter, pytest.

---

## Table of Contents

1. [Overview](#1-overview)
2. [Code Review (v1.6 to v1.8)](#2-code-review-v16-to-v18)
   - [2.1 v1.5.0 Baseline (MySQL integration)](#21-v150-baseline-mysql-integration)
   - [2.2 v1.6.0 Update Account and Customer Lookup](#22-v160-update-account-and-customer-lookup)
   - [2.3 v1.7.0 Theme Registry (Gruvbox)](#23-v170-theme-registry-gruvbox)
   - [2.4 v1.8.0 Security and Robustness Audit](#24-v180-security-and-robustness-audit)
3. [My Thoughts and Prompt Timeline](#3-my-thoughts-and-prompt-timeline)
   - [3.1 v1.5.0 MySQL integration](#31-v150-mysql-integration)
   - [3.2 The PLEASECHANGEME follow-up](#32-the-pleasechangeme-follow-up)
   - [3.3 v1.6.0 Update Account and lookup](#33-v160-update-account-and-lookup)
   - [3.4 v1.7.0 Themable UI](#34-v170-themable-ui)
   - [3.5 v1.8.0 Testing audit](#35-v180-testing-audit)
   - [3.6 shell.nix follow-up](#36-shellnix-follow-up)
   - [3.7 Loose thoughts and limitations](#37-loose-thoughts-and-limitations)
4. [Screenshots and Testing (chronological)](#4-screenshots-and-testing-chronological)
   - [4.1 v1.5.0 Database integration](#41-v150-database-integration)
   - [4.2 v1.6.0 Update Account and Lookup](#42-v160-update-account-and-lookup)
   - [4.3 v1.7.0 Gruvbox theme](#43-v170-gruvbox-theme)
   - [4.4 v1.8.0 Testing audit](#44-v180-testing-audit)
5. [Test Results Summary](#5-test-results-summary)
6. [Limitations and Reflection](#6-limitations-and-reflection)
7. [Appendix](#7-appendix)

---

## 1. Overview

The week 6 assignment was: add MySQL to the banking app, keep each customer's
name, **address**, account number, and balance in a database, keep the
transaction audit trail in the text file, integrate it into the GUI, and
**document everything** (profile, prompts, testing, screenshots).

This document records that work. It is written version by version because the
assignment grew into four releases in one day:

| Version | Theme | Tests |
|---------|-------|-------|
| 1.5.0 | MySQL persistence (`db_store.py`), address field, retire `accounts.txt` | 51 |
| 1.6.0 | Update Account button, 6-field file fallback, auto-loading alphabetical lookups | 59 |
| 1.7.0 | Selectable theme registry (Gruvbox default, Cloud Blue kept) + live toggle | 66 |
| 1.8.0 | Security/robustness audit: injection, connection drops, constraints, races | 163 |

Everything was driven by prompts to an AI assistant, reviewed by me, and every
change is logged in `results.md`. The two things a potential employer should
look at - the **Program Specification** and the **prompt log** - are covered in
section 2 and section 3 respectively.

---

## 2. Code Review (v1.6 to v1.8)

The short version of the layering, which has not changed since week 5:

```
customer.py         -> domain: Customer + validators + money rules
bank_store.py       -> file persistence (AccountStore/TransactionLog) + BankService
db_store.py         -> MySQL persistence (MySqlAccountStore) + DB-first factory
storage_errors.py   -> StorageError / ConnectionLostError (v1.8.0)
theme.py            -> palette registry + theme persistence (v1.7.0)
bank_controller.py  -> headless form state + button logic (no tkinter)
bank_gui.py         -> tkinter view over the controller
```

The GUI never touches storage; it talks to `BankService`, and the storage engine
underneath (`AccountStore` or `MySqlAccountStore`) is swappable because both
implement the same method surface.

### 2.1 v1.5.0 Baseline (MySQL integration)

This is the foundation the rest builds on, so it is worth a short recap.

- **New `db_store.py`** with `MySqlAccountStore`, a drop-in replacement for
  `AccountStore`. Same methods (`ensure_file_exists`, `read_all_accounts`,
  `find_account`, `next_account_number`, `add_account`, `update_balance`) plus
  `add_customer`, `migrate_from_account_file`, and `build_default_account_store()`.
- **Schema** (matches the setup note):

  ```sql
  CREATE TABLE IF NOT EXISTS customers (
    account_number INT PRIMARY KEY,
    last_name      VARCHAR(64)  NOT NULL,
    first_name     VARCHAR(64)  NOT NULL,
    middle_name    VARCHAR(64)  NULL,
    address        VARCHAR(255) NOT NULL,
    balance        DECIMAL(12,2) NOT NULL DEFAULT 0.00
  );
  ```

- **Every value is a `%s` placeholder** ("nothing is string-formatted into SQL").
- **Money is `decimal.Decimal`**, never float, so `DECIMAL(12,2)` round-trips exactly.
- **Address is new vs. the old text file.** Blank addresses default to
  `DEFAULT_ADDRESS = "PLEASECHANGEME"` so the `NOT NULL` column is always satisfiable.
- **`build_default_account_store()`** is DB-first: if MySQL or the driver is
  missing it warns and returns the file-backed `AccountStore`, so the GUI still opens.
- **`accounts.txt` was migrated** (3 rows) into `bank.customers` and then retired
  (`git rm`); the original is preserved in git history.
- **`shell.nix`** gained `python3Packages.mysql-connector`.

### 2.2 v1.6.0 Update Account and Customer Lookup

Two features, both requested in one prompt.

**Update Account button.** A second button sits immediately to the right of the
greyed-out Create Account button in the Customer Information frame. It is a pure
state rule, so it lives in the controller:

```python
def resolve_widget_states(user_mode, has_loaded_account=False):
    is_new_user = user_mode == NEW_USER_MODE
    return {
        "balance_editable": is_new_user,
        "create_button_enabled": is_new_user,
        "update_button_enabled": (not is_new_user) and has_loaded_account,
        "transaction_section_enabled": not is_new_user,
    }
```

The SQL is a parameterised `UPDATE` of the mutable identity fields:

```sql
UPDATE customers
   SET last_name = %s, first_name = %s, middle_name = %s, address = %s
 WHERE account_number = %s
```

`BankService.update_account()` reuses the exact validators from
`create_account`, preserves balance/account type, and writes **no** transaction
log entry (editing a name or address is not a money movement).

**File fallback fixed to all fields.** The file record grew from 5 to 6 fields
(`number,last,first,middle,address,balance`), so the offline fallback stores the
address too and `update_account` behaves identically on both backends. A legacy
5-field file is imported once with `python3 db_store.py --migrate`.

**Customer Lookup rewritten.** Instead of a ranked free-text search, the dialog
now auto-loads **every** account in alphabetical order and filters live:

- `BankService.list_accounts_alphabetically()` sorts by last, then first, then
  account number (case-insensitive).
- the pure `filter_accounts(customers, query)` matches a substring of the account
  number or full name, preserving the sort and needing no repeated DB reads.
- the old ranked `search_accounts()` is kept and still tested.

### 2.3 v1.7.0 Theme Registry (Gruvbox)

The look was rebuilt around a palette registry in **`theme.py`** (tkinter-free,
unit-testable):

- `THEMES = {"Gruvbox": {...}, "Cloud Blue": {...}}` - every palette defines the
  identical 25-role set (guarded by a test).
- `apply_theme(name)` mutates the shared `THEME` dict **in place**, so every
  widget that reads it follows; an unknown name falls back to Gruvbox.
- `history_tag_for_line()` maps a history row to a semantic colour tag.

In `bank_gui.py` every themed widget is created through a small factory that
registers a **painter** and paints once immediately. Switching theme calls
`repaint_all_themed_widgets()`, which recolours the open windows **live** (no
rebuild, history and form state preserved):

| Level | What it controls |
|-------|------------------|
| Role-level | `base`, `pane`, `field_bg`, `surface_accent`, `select_bg`, `scrollbar_*`, `success/error/warning/info`, ... |
| Per-widget/state | buttons (enabled/disabled), radios (selected), entries (normal/readonly/disabled), listbox selection, focus ring, scrollbar |
| Per-text-span | history rows tagged COMPLETED green / FAILED red / CTR orange |

The in-app **Theme** toggle (button-style radios in the side Menu) recolours
instantly and persists the choice to `.bank_theme` (gitignored). Native OS
window chrome and `messagebox` popups are outside the palette.

### 2.4 v1.8.0 Security and Robustness Audit

A full audit pass, driven by a list of things to hunt for. Findings and fixes:

| # | Finding | Resolution |
|---|---------|------------|
| 1 | table name only `isalnum()`-checked (accepted `1foo`) | strict `^[A-Za-z_][A-Za-z0-9_]*$` |
| 2 | mid-run MySQL errors crashed the GUI callback | translate to `StorageError`, reconnect + retry once, then `ConnectionLostError`; service/controller return messages |
| 3 | signed balance column allowed negatives | `CHECK (balance >= 0)` + `ensure_constraints()` / `--upgrade-schema` |
| 4 | a malformed file line raised out of a lookup | malformed 6-field lines are skipped |
| 5 | read-modify-write race (lost update) | atomic `apply_transaction` (`SELECT ... FOR UPDATE` / thread lock) |
| 6 | an over-long name tripped MySQL `DataError` | app-level `MAX_NAME_LENGTH = 64` validation |

New files: **`storage_errors.py`** (`StorageError`, `ConnectionLostError`),
**`bank_test_helpers.py`** (shared doubles/factories), **`conftest.py`** (shared
fixtures), and **`test_audit.py`** (97 new tests). The number of tests went from
66 to **163**.

The atomic write path is the most interesting addition:

```python
def _apply_transaction_operation(self, account_number, amount, transaction_type):
    cursor = self.connection.cursor(dictionary=True)
    try:
        self.connection.rollback()          # clear any implicit read transaction
        self.connection.start_transaction()
        cursor.execute(
            f"SELECT ... FROM {self.table_name} "
            f"WHERE account_number = %s FOR UPDATE", (account_number,))
        ...                                  # apply deposit/withdraw, then UPDATE + commit
```

The row lock is held for the whole read-modify-write, so two concurrent
withdrawals can never both act on the same starting balance.

---

## 3. My Thoughts and Prompt Timeline

This section puts my prompts next to the version they produced, so the thinking
process is visible in order. (Full raw prompt/response text lives in
`wk6-prompts.md`.)

### 3.1 v1.5.0 MySQL integration

> "goal database integration with mysql for account information. read
> ./docjar/notebin/wk6/mysql-setup.txt to impliment a table for customers: like
> account number first middle last names, and balence. add a new file to handle
> db called db_store.py in an isolated class, it would swap out AccountStore.
> also read all files within here to understand what is needed to understand the
> codebase."

**My thinking:** I wanted the database to be a *drop-in* for the file store, not
a rewrite. So I asked specifically for "an isolated class that swaps out
AccountStore". I also made the AI read the whole codebase first. Before coding I
was asked four design questions and chose: full address integration through the
whole stack, migrate-then-retire `accounts.txt` (keep `AccountStore` as a
fallback), fall back to files if MySQL is down, and defer the submission doc
until everything works.

### 3.2 The PLEASECHANGEME follow-up

> "for the address field, lets set it's devault value as 'PLEASECHANGEME'"

**My thinking:** the column is `NOT NULL`, and I did not want a blank address to
break inserts. Setting a visible placeholder makes "not filled in yet" obvious
in the table, and it matched the setup note.

### 3.3 v1.6.0 Update Account and lookup

> "lets add an update account button to the right of the greyed out Create
> account button within the existing User catagory. so a user can update an
> address. impliment an sql query to update the account fields. automate it
> within the codebase. the app should handle it. also for customerlookup i would
> like it to where it loads the accounts automatically but allows the users to
> hone in on what they search. sort it alphebetically."

**My thinking:** after the DB was in, I noticed the
app could *create* accounts but never *edit* them - a real gap once addresses
exist. I placed the button beside Create Account because that is where a user
already looks for account-level actions. For the lookup, the old ranked search
was fine but not friendly; auto-loading everything and filtering felt closer to
how a real account roster behaves. I also used this prompt to force the file
fallback to store the address (all fields), removing the earlier limitation.

### 3.4 v1.7.0 Themable UI

> "utilising the guide in the readme guidlines: apply a side menu Theme toggle
> for 1.7.0"

**My thinking:** I had been criticised on the look, and I like Gruvbox. I wanted
to see how fine-grained the colouring could get, and I wanted a switch rather
than committing to one palette - so Cloud Blue is kept.

### 3.5 v1.8.0 Testing audit

> "testing audit. hunt for more test cases like (this includes updating the test
> script): SQL injection ... connection drops ... constraint violations ...
> parse_positive_amount + Gui edgecases ... floating-point precision ...
> race conditions ... comprehensive pytest fixtures ..."

**My thinking:** the app worked, but "works" is not the same as "proven". I
listed the scary categories myself (injection, drops, constraints, precision,
races) and asked for dedicated tests **and** the fixes they would need. The
audit found six concrete issues (section 2.4) that a casual test would have
missed. This is the "be specific when auditing" lesson from a previous project:
being precise found problems I did not know were there.

Four follow-up decisions: reconnect+retry once then fail; atomic `FOR UPDATE`
for races; add the `CHECK` + strict table regex; put the tests in a new
`conftest.py` + `test_audit.py`.

### 3.6 shell.nix follow-up

> "please update the shell.nix aliases to reflect the new tests. If it is
> needed."

**My thinking:** the `test` alias only ran `test_bank.py`, so the new
`test_audit.py` would have been silently skipped. It *was* needed. I kept the
change minimal (fix `test`, fix the broken `watch` column) rather than adding a
pile of new aliases.

### 3.7 Loose thoughts and limitations

From `thoughts.md` (edited as I went):

- Some limitations: an app that runs only on a local machine can have issues when
  moved to other systems - I know it isn't a necessary worry for this project.
- Implementing SQL turned out to be pretty easy.
- After the update I noticed I didn't have an Update Account function.
- After the testing audit, I want to note there were tests that failed during
  implementation; I couldn't record all of it, but it covered a lot.
- After criticism of the look I tapped into a basic Gruvbox theme and added a
  button to switch between themes.

---

## 4. Screenshots and Testing (chronological)

For each version: the test status and the update first, then the screenshot(s)
with a short description and why it matters. All screenshots are from
2026-09-30; ordering is by version.

### 4.1 v1.5.0 Database integration

**Tests:** `51/51 passed` (41 from week 5, + 10 for the address field and the
MySQL store). The DB tests run against a throwaway `customers_test` table and
skip cleanly when MySQL is unavailable.

**Update:** `db_store.py` added; address integrated end to end; `accounts.txt`
migrated and retired.

![MySQL customers schema and row count](imgbin/db.png)

*The `customers` table exists with the exact required columns - `address`, and
`balance DECIMAL(12,2)` - and holds the 3 migrated rows. This is the core proof
that the database is real and the schema matches the professor's required
fields (name, address, account number, balance).*

![Main window after a database-backed transaction](imgbin/t1.1.png)

*The GUI after a transaction against account 1000 (address "batman local",
balance $611.30), with the history rows showing the failed attempt then the
$111.00 withdrawal. This shows the GUI reading/writing through the database with
the audit trail still landing in `transactions.txt`.*

![Original ranked Customer Lookup](imgbin/t1.png)

*The **old** lookup (before v1.6): a ranked "best match first" search. Kept here
as the "before" so the v1.6 redesign is visible.*

### 4.2 v1.6.0 Update Account and Lookup

**Tests:** `59/59 passed` (+ 8 for Update Account, the 6-field fallback, the
alphabetical list, the filter, and the lookup dialog).

**Update:** Update Account button + `UPDATE` SQL; 6-field file fallback;
auto-loading alphabetical lookup with a live filter.

![Update Account button added](imgbin/update-accountButton-update.png)

*The Update Account button now sits to the right of the greyed-out Create
Account button. Its enable rule (Existing User + a loaded account) is what keeps
a new-account draft from being editable.*

![Editing the address for account 1001](imgbin/rename-street-p1.png)

*Account 1001 loaded, address being changed to "batman street". This is the
exact workflow the professor asked about - a user updating an address.*

![Address persisted in MySQL](imgbin/rename-street-p2.png)

*The `db` alias output showing 1001 now carries "batman street". This is the
"why it matters": the edit went through the SQL `UPDATE` and actually persisted
to the database.*

![Account after a transaction](imgbin/after%20a%20transaction.png)

*Account 1001 after a later transaction ($3211.00), still showing the saved
address and the Update Account button that is now enabled because a real account
is loaded.*

![Database view after the transaction](imgbin/after%20a%20transaction%20db%20look.png)

*The database view of the same moment: 1000/1001/1002 with addresses and the
updated balance. It ties the on-screen balance to the stored row.*

![New auto-loading alphabetical Customer Lookup](imgbin/lookup-update.png)

*The redesigned lookup: every account is listed A-Z on open (1000, 1001, 1002)
and the Filter box narrows the list live. This is the "loads automatically, hone
in on what you search, sorted alphabetically" behaviour.*

### 4.3 v1.7.0 Gruvbox theme

**Tests:** `66/66 passed` (+ 7 for the theme registry, persistence, history tags,
and the live toggle).

**Update:** `theme.py` registry (Gruvbox default, Cloud Blue kept), live recolour,
history colour-tags, remembered preference.

![Gruvbox theme with the Theme toggle](imgbin/gruvbox-update.png)

*The whole UI rendered in the Gruvbox palette, with the new Theme toggle
(Gruvbox selected) in the side menu. This shows the theming is real and
switchable rather than a one-off colour change, and that the Theme control lives
where the other navigation does.*

### 4.4 v1.8.0 Testing audit

**Tests:** `163/163 passed` (the 66 above plus 97 audit tests - many
parametrised - with no skips). Categories: SQL injection, connection drops and
reconnect, DB constraints, amount/GUI edges, decimal precision, and concurrency
races.

**Update:** `storage_errors.py`, strict table-name regex, `CHECK (balance >= 0)`,
reconnect+retry, atomic `apply_transaction`, name-length validation,
`conftest.py` + `bank_test_helpers.py` + `test_audit.py`. The live `customers`
table was upgraded with the CHECK constraint.

*(No new GUI screenshot for v1.8.0 - it is a backend/robustness release. The
evidence is the test suite and the schema upgrade shown in section 5/7.)*

---

## 5. Test Results Summary

| Version | Suite | Result |
|---------|-------|--------|
| 1.5.0 | `pytest test_bank.py` | 51 passed |
| 1.6.0 | `pytest test_bank.py` | 59 passed |
| 1.7.0 | `pytest test_bank.py` | 66 passed |
| 1.8.0 | `pytest` (test_bank.py + test_audit.py) | 163 passed |

Representative v1.8.0 audit results:

| Category | Example | Result |
|----------|---------|--------|
| SQL injection | `"customers; DROP TABLE customers"` rejected; hostile name stored literally, table survives | PASS |
| Connection drop | `OperationalError` -> reconnect+retry once -> else `ConnectionLostError`; service returns a message | PASS |
| Constraints | duplicate PK / NOT NULL / over-long / negative balance all -> `StorageError`; `CHECK` present | PASS |
| Amount/GUI edges | `NaN`, `Infinity`, `$100`, `1,000`, `0.005`, `1e999`, 30-digit, unicode digits, `None` | PASS |
| Decimal precision | `0.30-0.10-0.10 == 0.10`; 100x`0.01 == 1.00`; `as_money(0.1+0.2) == 0.30` | PASS |
| Races | two threads $500-$100 -> $300; 10 concurrent $100 -> exactly 5 succeed, balance $0; MySQL `FOR UPDATE` -> $300 | PASS |

Live schema upgrade (real `bank` database):

```
CONSTRAINT `chk_customers_balance_nonneg` CHECK ((`balance` >= 0))
```

---

## 6. Limitations and Reflection

**What worked well**

- The drop-in `MySqlAccountStore` meant weeks 4-5 code and tests kept working
  while the storage engine changed underneath - only the store and a few
  signatures changed.
- Injected clock + `tmp_path` fixtures made every timestamp and file isolated and
  repeatable.
- Being specific in the audit prompt found six real issues, not just more tests.

**Limitations I am aware of**

- Local-only: the DB, socket auth (no password), and `/var/lib/mysql` are not in
  git and not network-safe. Moving machines means dumping/restoring the DB.
- The file fallback is a fallback: it now stores all fields, but it is still a
  single machine's text file.
- The reconnect/retry is deliberately single-shot; a persistent outage surfaces a
  user-facing message ("Database unavailable - please try again"), not an
  infinite retry loop.
- True multi-threaded use of one DB connection is not supported; concurrency
  safety is per-transaction (row locks) and the GUI itself is single-threaded.
- Native OS window chrome and `messagebox` dialogs cannot be themed.
- The theme preference is stored in `.bank_theme` in the working directory; a
  read-only directory simply means it does not persist.

**What I would improve next**

- A small settings/preferences dialog instead of editing `.bank_theme`/env vars.
- Account deletion and account type beyond Checking.
- Richer screenshots/walkthrough for the v1.8.0 backend release.

---

## 7. Appendix

### 7.1 Condensed pytest output

```
$ nix-shell --run "python3 -m pytest -q"
........................................................................ [ 44%]
........................................................................ [ 88%]
...................                                                      [100%]
163 passed in 0.66s
```

Representative verbose lines (full log in `results.md`):

```
test_bank.py::test_1_create_account_john PASSED
test_bank.py::test_49_db_service_end_to_end PASSED
test_bank.py::test_54_db_update_account_fields PASSED
test_bank.py::test_64_gui_theme_toggle_recolors PASSED
test_audit.py::test_injected_name_value_is_stored_literally PASSED
test_audit.py::test_mysql_store_reconnects_and_retries_once PASSED
test_audit.py::test_negative_balance_insert_rejected PASSED
test_audit.py::test_db_concurrent_withdrawals_no_lost_update PASSED
```

### 7.2 v1.8.0 failures seen during implementation (and fixes)

| Test | Failure | Fix |
|------|---------|-----|
| `test_49_db_service_end_to_end` | `Transaction already in progress` | `rollback()` before `start_transaction()` |
| `test_db_killed_connection_is_handled` | `module 'mysql.connector' has no attribute 'connector'` | use `mysql.connect(...)` |
| `test_parse_positive_amount_rejections[1_000]` | `Decimal("1_000")` is valid | moved to the acceptance cases |
| `test_random_sequence_invariant` / `test_sequential_double_withdraw_no_overdraft` | `NameError: stored_balance` | imported the shared helper |
| `test_stale_controller_double_withdraw` | controllers defaulted to Deposit | set `transaction_type = "Withdrawal"` |
| (17 DB tests) | constraint-name collision | per-table name `chk_<table>_balance_nonneg` |

### 7.3 Files touched (v1.5.0 - v1.8.0)

```
customer.py         1.5.0 -> 1.8.0
bank_store.py       1.5.0 -> 1.8.0
db_store.py         new 1.5.0 -> 1.8.0
bank_controller.py  1.5.0 -> 1.8.0
bank_gui.py         1.5.0 -> 1.7.0
theme.py            new 1.7.0
storage_errors.py   new 1.8.0
bank_test_helpers.py new 1.8.0
conftest.py         new 1.8.0
test_bank.py        1.5.0 -> 1.8.0
test_audit.py       new 1.8.0
shell.nix           mysql-connector; test/watch aliases
README.md / results.md / docjar/park.jones.psd.md  updated each version
accounts.txt        migrated to MySQL, retired
```
