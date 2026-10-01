"""
SimpleBankOrderly - Shared storage exceptions.
Version: 1.8.0

A tiny, dependency-free module so the database layer (db_store.py) can raise
storage failures and the service layer (bank_store.py) can catch them without
importing db_store (which would create a cycle).

    StorageError        -> any backend failure (database translated error).
    ConnectionLostError -> the connection dropped AND the single reconnect+retry
                           also failed.

NOTABLE: BankService catches these and turns them into user-facing messages, so
a database problem becomes a dialog instead of an unhandled exception inside a
tkinter callback.
"""

__version__ = "1.8.0"


class StorageError(Exception):
    """Any storage-backend failure (file or database), already human-readable."""


class ConnectionLostError(StorageError):
    """The database connection was lost and the one reconnect+retry failed."""
