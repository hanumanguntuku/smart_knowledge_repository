"""
Database management module for Smart Knowledge Repository
"""
import sqlite3
import json
import logging
from contextlib import contextmanager
from typing import Dict, List, Optional, Any
from datetime import datetime
import os
from .config import config


class DatabaseManager:
    """Database manager for SQLite operations"""
    
    def __init__(self, db_path: str = None):
        # Track whether the caller passed an explicit path. If not, we'll
        # resolve db_path from the global config at connection time so tests
        # that patch config.sqlite_db_path are respected.
        self._explicit_db_path = db_path is not None
        self.db_path = db_path or config.sqlite_db_path
        self.logger = logging.getLogger(__name__)
        self.init_database()
    
    def init_database(self):
        """Initialize database with schema"""
        # Ensure data directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        # Execute schema using an explicit connection and ensure it's closed
        conn = self.get_connection()
        try:
            schema_path = "schemas/database_schema.sql"
            if os.path.exists(schema_path):
                with open(schema_path, 'r', encoding='utf-8') as f:
                    conn.executescript(f.read())
                self.logger.info("Database initialized successfully")
            else:
                self.logger.warning(f"Schema file not found: {schema_path}")
        finally:
            try:
                conn.close()
            except Exception:
                pass
    
    def get_connection(self):
        """Return a new sqlite3.Connection configured for use.

        The returned connection can be used as a context manager (sqlite3 supports
        the context manager protocol) so existing code that does
            with self.get_connection() as conn:
        will continue to work. Tests that call get_connection() directly and use
        conn.cursor() will also work because a real Connection object is returned.
        """
        # Resolve db_path dynamically when the instance was not created with
        # an explicit path so that tests can monkeypatch config.sqlite_db_path
        # after construction.
        db_path = self.db_path if self._explicit_db_path else getattr(config, 'sqlite_db_path', self.db_path)
        # Debug: log the path used for the connection to help tests diagnose
        try:
            self.logger.debug(f"Opening SQLite DB at {db_path}")
        except Exception:
            pass
        conn = sqlite3.connect(db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA journal_mode = WAL")  # Better concurrency
        except Exception:
            # PRAGMA may fail on some SQLite builds; ignore PRAGMA errors
            pass
        return conn
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict]:
        """Execute query and return results as dictionaries"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            rows = cursor.fetchall()
            # If this was not a SELECT, ensure changes are committed so they
            # are visible to other connections/tests.
            try:
                if not query.strip().lower().startswith('select'):
                    conn.commit()
            except Exception:
                pass
            # Return sqlite3.Row objects which support numeric and key access
            return rows
        except Exception as e:
            self.logger.error(f"Database error: {e}")
            return []
        finally:
            try:
                conn.close()
            except Exception:
                pass
    
    def execute_insert(self, query: str, params: tuple = None) -> int:
        """Execute insert query and return last row id"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            conn.commit()
            return cursor.lastrowid
        finally:
            try:
                conn.close()
            except Exception:
                pass
    
    def execute_update(self, query: str, params: tuple = None) -> int:
        """Execute update/delete query and return affected rows"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            conn.commit()
            return cursor.rowcount
        finally:
            try:
                conn.close()
            except Exception:
                pass

    # Backwards-compatible convenience methods expected by older tests/code
    def execute_non_query(self, query: str, params: tuple = None) -> bool:
        """Execute a statement that does not return rows (DDL/DML).

        Returns True on success, False on failure.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            conn.commit()
            return True
        except Exception as e:
            self.logger.error(f"Database error during non-query: {e}")
            return False
        finally:
            try:
                conn.close()
            except Exception:
                pass

    def close(self):
        """Compatibility close method (no-op).

        DatabaseManager uses short-lived connections; there's nothing to close on the
        manager itself, so this method exists only for backward compatibility with
        tests that expect a close() method.
        """
        return


# Global database instance
db = DatabaseManager()
