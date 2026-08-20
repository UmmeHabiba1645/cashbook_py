"""
File-based persistence for the Cashbook.

Transactions are stored as a JSON array of objects in a data file.
JSON was chosen over CSV as the primary store because it keeps typed
values (numbers vs strings) and is trivial to extend with new fields
later without breaking a fixed column layout. A CSV export function is
still provided separately (see manager.py) since many small-business
users expect to be able to open their records in a spreadsheet.
"""

import json
import os

from .exceptions import StorageError


class JSONStore:
    def __init__(self, filepath):
        self.filepath = filepath
        directory = os.path.dirname(self.filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        if not os.path.exists(self.filepath):
            self._write_raw([])

    def load(self):
        """Return the raw list of transaction dicts from disk."""
        if not os.path.exists(self.filepath):
            return []
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return []
                return json.loads(content)
        except json.JSONDecodeError as exc:
            raise StorageError(
                f"Data file '{self.filepath}' is corrupted: {exc}"
            ) from exc
        except OSError as exc:
            raise StorageError(f"Could not read data file: {exc}") from exc

    def save(self, records):
        """Persist a list of transaction dicts to disk."""
        self._write_raw(records)

    def _write_raw(self, records):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(records, f, indent=2)
        except OSError as exc:
            raise StorageError(f"Could not write data file: {exc}") from exc
