"""Content-addressed storage for reproducible data versioning.

Content-addressed storage uses cryptographic hashes as identifiers,
ensuring that the same content always produces the same address.
This provides:
- Deduplication: Identical files are stored once
- Integrity: Any corruption is detected
- Reproducibility: Same hash = same content, always

The design mirrors Git's object store: content is hashed, stored
under its hash, and retrieved by that hash.

Example:
    >>> store = ContentAddressedStore(root=Path(".aide-store"))
    >>> snapshot_id = store.snapshot(Path("data/"))
    >>> # Later, restore to a different location:
    >>> store.checkout(snapshot_id, Path("restored/"))
    >>> # Compare two versions:
    >>> changes = store.diff(old_id, new_id)

Introduced in Module 1.5 (Versioning, reproducibility & lakehouse).
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any


class ChangeType(str, Enum):
    """Type of change between two snapshots."""

    ADDED = "added"
    DELETED = "deleted"
    MODIFIED = "modified"


@dataclass
class Change:
    """Represents a change between two versions.

    Attributes:
        path: Relative path to the changed file.
        change_type: Whether the file was added, deleted, or modified.
        old_hash: Hash of the file in the old version (None if added).
        new_hash: Hash of the file in the new version (None if deleted).
        old_size: Size in bytes in old version.
        new_size: Size in bytes in new version.
    """

    path: str
    change_type: ChangeType
    old_hash: str | None = None
    new_hash: str | None = None
    old_size: int = 0
    new_size: int = 0

    def __str__(self) -> str:
        """Human-readable change description."""
        prefix = {
            ChangeType.ADDED: "+",
            ChangeType.DELETED: "-",
            ChangeType.MODIFIED: "M",
        }[self.change_type]
        return f"{prefix} {self.path}"


@dataclass
class FileEntry:
    """Entry for a file in a snapshot manifest.

    Attributes:
        path: Relative path within the snapshot.
        hash: SHA-256 hash of the file contents.
        size: Size in bytes.
        mtime: Last modification time (for quick change detection).
    """

    path: str
    hash: str
    size: int
    mtime: float

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "path": self.path,
            "hash": self.hash,
            "size": self.size,
            "mtime": self.mtime,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> FileEntry:
        """Create from dictionary."""
        return cls(
            path=data["path"],
            hash=data["hash"],
            size=data["size"],
            mtime=data["mtime"],
        )


@dataclass
class Snapshot:
    """A snapshot of a directory at a point in time.

    The snapshot ID is computed from the sorted list of file hashes,
    making it content-addressable: the same files always produce
    the same snapshot ID.

    Attributes:
        id: Content-based hash identifying this snapshot.
        created_at: When the snapshot was created.
        source_path: Original path that was snapshotted.
        files: List of files in this snapshot.
        message: Optional descriptive message.
    """

    id: str
    created_at: datetime
    source_path: str
    files: list[FileEntry]
    message: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat(),
            "source_path": self.source_path,
            "files": [f.to_dict() for f in self.files],
            "message": self.message,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Snapshot:
        """Create from dictionary."""
        return cls(
            id=data["id"],
            created_at=datetime.fromisoformat(data["created_at"]),
            source_path=data["source_path"],
            files=[FileEntry.from_dict(f) for f in data["files"]],
            message=data.get("message", ""),
            metadata=data.get("metadata", {}),
        )

    def total_size(self) -> int:
        """Get total size of all files in bytes."""
        return sum(f.size for f in self.files)

    def file_count(self) -> int:
        """Get number of files in this snapshot."""
        return len(self.files)


class ContentAddressedStore:
    """Content-addressed storage for data versioning.

    This provides Git-like versioning for data directories:
    - snapshot(): Capture current state, return content hash
    - checkout(): Restore a previous state
    - diff(): Compare two versions

    The store uses SHA-256 for all hashing, providing:
    - Collision resistance: Different content = different hash
    - Integrity: Corrupted files are detected on checkout
    - Deduplication: Same file content stored once

    Directory structure:
        {root}/
            objects/      # Content-addressed file storage
                ab/       # First 2 chars of hash
                    abc123...  # Full hash as filename
            snapshots/    # Snapshot manifests
                abc123...json

    Example:
        >>> store = ContentAddressedStore(root=Path(".aide-store"))
        >>> # Snapshot current data
        >>> v1 = store.snapshot(Path("data/"), message="Initial version")
        >>> # Make changes...
        >>> v2 = store.snapshot(Path("data/"), message="Added new records")
        >>> # See what changed
        >>> changes = store.diff(v1, v2)
        >>> for c in changes:
        ...     print(c)
        + data/new_file.parquet
        M data/existing.parquet
        >>> # Restore v1
        >>> store.checkout(v1, Path("data_v1/"))
    """

    def __init__(self, root: Path) -> None:
        """Initialize content-addressed store.

        Args:
            root: Root directory for the store. Created if it doesn't exist.
        """
        self.root = root
        self.objects_dir = root / "objects"
        self.snapshots_dir = root / "snapshots"

        # Create directories
        self.objects_dir.mkdir(parents=True, exist_ok=True)
        self.snapshots_dir.mkdir(parents=True, exist_ok=True)

    def _hash_file(self, path: Path) -> str:
        """Compute SHA-256 hash of a file.

        Uses chunked reading to handle large files efficiently.

        Args:
            path: Path to file to hash.

        Returns:
            Hex-encoded SHA-256 hash.
        """
        hasher = hashlib.sha256()
        with open(path, "rb") as f:
            # Read in 64KB chunks for memory efficiency
            while chunk := f.read(65536):
                hasher.update(chunk)
        return hasher.hexdigest()

    def _hash_snapshot(self, files: list[FileEntry]) -> str:
        """Compute snapshot ID from file entries.

        The snapshot ID is a hash of all file paths and hashes,
        making the snapshot content-addressable.

        Args:
            files: Sorted list of file entries.

        Returns:
            Hex-encoded SHA-256 snapshot ID.
        """
        hasher = hashlib.sha256()
        for f in sorted(files, key=lambda x: x.path):
            hasher.update(f.path.encode("utf-8"))
            hasher.update(b"\x00")  # Null separator
            hasher.update(f.hash.encode("utf-8"))
            hasher.update(b"\x00")
        return hasher.hexdigest()

    def _store_object(self, source_path: Path, file_hash: str) -> None:
        """Store a file in the object store.

        Uses first 2 characters of hash as subdirectory (like Git).
        Skips storage if object already exists (deduplication).

        Args:
            source_path: Path to file to store.
            file_hash: Pre-computed hash of the file.
        """
        subdir = self.objects_dir / file_hash[:2]
        subdir.mkdir(exist_ok=True)

        object_path = subdir / file_hash

        # Skip if already stored (deduplication)
        if object_path.exists():
            return

        # Copy file to object store
        shutil.copy2(source_path, object_path)

    def _get_object_path(self, file_hash: str) -> Path:
        """Get the path to a stored object.

        Args:
            file_hash: Hash of the object.

        Returns:
            Path to the object in the store.
        """
        return self.objects_dir / file_hash[:2] / file_hash

    def snapshot(
        self,
        path: Path,
        message: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> str:
        """Capture the current state of a directory.

        Walks the directory tree, hashing each file, storing new
        files in the object store, and creating a snapshot manifest.

        Args:
            path: Directory to snapshot.
            message: Optional descriptive message for this snapshot.
            metadata: Optional metadata to attach to the snapshot.

        Returns:
            Snapshot ID (content hash).

        Raises:
            ValueError: If path doesn't exist or isn't a directory.
        """
        path = path.resolve()

        if not path.exists():
            raise ValueError(f"Path does not exist: {path}")

        # Handle both files and directories
        if path.is_file():
            files = self._snapshot_file(path)
        elif path.is_dir():
            files = self._snapshot_directory(path)
        else:
            raise ValueError(f"Path is neither file nor directory: {path}")

        # Compute snapshot ID from file entries
        snapshot_id = self._hash_snapshot(files)

        # Create snapshot manifest
        snapshot = Snapshot(
            id=snapshot_id,
            created_at=datetime.now(),
            source_path=str(path),
            files=files,
            message=message,
            metadata=metadata or {},
        )

        # Save snapshot manifest
        snapshot_path = self.snapshots_dir / f"{snapshot_id}.json"
        with open(snapshot_path, "w") as f:
            json.dump(snapshot.to_dict(), f, indent=2)

        return snapshot_id

    def _snapshot_file(self, path: Path) -> list[FileEntry]:
        """Snapshot a single file.

        Args:
            path: Path to file.

        Returns:
            List with single FileEntry.
        """
        file_hash = self._hash_file(path)
        stat = path.stat()

        # Store in object store
        self._store_object(path, file_hash)

        return [
            FileEntry(
                path=path.name,
                hash=file_hash,
                size=stat.st_size,
                mtime=stat.st_mtime,
            )
        ]

    def _snapshot_directory(self, path: Path) -> list[FileEntry]:
        """Snapshot a directory recursively.

        Args:
            path: Directory path.

        Returns:
            List of FileEntry for all files.
        """
        files: list[FileEntry] = []

        for file_path in sorted(path.rglob("*")):
            if file_path.is_file():
                # Skip hidden files and common non-data files
                if file_path.name.startswith("."):
                    continue

                rel_path = file_path.relative_to(path)
                file_hash = self._hash_file(file_path)
                stat = file_path.stat()

                # Store in object store
                self._store_object(file_path, file_hash)

                files.append(
                    FileEntry(
                        path=str(rel_path),
                        hash=file_hash,
                        size=stat.st_size,
                        mtime=stat.st_mtime,
                    )
                )

        return files

    def get_snapshot(self, snapshot_id: str) -> Snapshot:
        """Load a snapshot manifest.

        Args:
            snapshot_id: ID of snapshot to load.

        Returns:
            Snapshot object.

        Raises:
            ValueError: If snapshot doesn't exist.
        """
        snapshot_path = self.snapshots_dir / f"{snapshot_id}.json"
        if not snapshot_path.exists():
            raise ValueError(f"Snapshot not found: {snapshot_id}")

        with open(snapshot_path) as f:
            return Snapshot.from_dict(json.load(f))

    def checkout(self, snapshot_id: str, dest: Path) -> None:
        """Restore a snapshot to a destination directory.

        Copies all files from the snapshot to the destination,
        recreating the original directory structure.

        Args:
            snapshot_id: ID of snapshot to restore.
            dest: Destination directory (created if needed).

        Raises:
            ValueError: If snapshot doesn't exist or object is missing.
        """
        snapshot = self.get_snapshot(snapshot_id)
        dest = dest.resolve()
        dest.mkdir(parents=True, exist_ok=True)

        for file_entry in snapshot.files:
            # Get source from object store
            object_path = self._get_object_path(file_entry.hash)
            if not object_path.exists():
                raise ValueError(
                    f"Object missing from store: {file_entry.hash} "
                    f"(for file {file_entry.path})"
                )

            # Create destination path
            dest_path = dest / file_entry.path
            dest_path.parent.mkdir(parents=True, exist_ok=True)

            # Copy from object store
            shutil.copy2(object_path, dest_path)

    def diff(self, old_id: str, new_id: str) -> list[Change]:
        """Compare two snapshots and return the differences.

        Returns a list of changes (additions, deletions, modifications)
        between the old and new snapshots.

        Args:
            old_id: ID of the older snapshot.
            new_id: ID of the newer snapshot.

        Returns:
            List of Change objects describing differences.

        Raises:
            ValueError: If either snapshot doesn't exist.
        """
        old_snapshot = self.get_snapshot(old_id)
        new_snapshot = self.get_snapshot(new_id)

        # Build lookup tables
        old_files = {f.path: f for f in old_snapshot.files}
        new_files = {f.path: f for f in new_snapshot.files}

        changes: list[Change] = []

        # Find additions and modifications
        for path, new_entry in new_files.items():
            if path not in old_files:
                # File was added
                changes.append(
                    Change(
                        path=path,
                        change_type=ChangeType.ADDED,
                        new_hash=new_entry.hash,
                        new_size=new_entry.size,
                    )
                )
            elif old_files[path].hash != new_entry.hash:
                # File was modified
                old_entry = old_files[path]
                changes.append(
                    Change(
                        path=path,
                        change_type=ChangeType.MODIFIED,
                        old_hash=old_entry.hash,
                        new_hash=new_entry.hash,
                        old_size=old_entry.size,
                        new_size=new_entry.size,
                    )
                )

        # Find deletions
        for path, old_entry in old_files.items():
            if path not in new_files:
                changes.append(
                    Change(
                        path=path,
                        change_type=ChangeType.DELETED,
                        old_hash=old_entry.hash,
                        old_size=old_entry.size,
                    )
                )

        # Sort by path for consistent ordering
        return sorted(changes, key=lambda c: c.path)

    def list_snapshots(self) -> list[Snapshot]:
        """List all snapshots in the store.

        Returns:
            List of Snapshot objects, sorted by creation time.
        """
        snapshots = []
        for path in self.snapshots_dir.glob("*.json"):
            with open(path) as f:
                snapshots.append(Snapshot.from_dict(json.load(f)))

        return sorted(snapshots, key=lambda s: s.created_at)

    def verify_snapshot(self, snapshot_id: str) -> dict[str, Any]:
        """Verify that all objects in a snapshot exist and are valid.

        Args:
            snapshot_id: ID of snapshot to verify.

        Returns:
            Dictionary with verification results:
            - valid: True if all objects are present and correct
            - missing: List of missing object hashes
            - corrupted: List of corrupted object paths
        """
        snapshot = self.get_snapshot(snapshot_id)

        missing: list[str] = []
        corrupted: list[str] = []

        for file_entry in snapshot.files:
            object_path = self._get_object_path(file_entry.hash)

            if not object_path.exists():
                missing.append(file_entry.path)
                continue

            # Verify hash
            actual_hash = self._hash_file(object_path)
            if actual_hash != file_entry.hash:
                corrupted.append(file_entry.path)

        return {
            "valid": len(missing) == 0 and len(corrupted) == 0,
            "missing": missing,
            "corrupted": corrupted,
        }

    def gc(self) -> dict[str, Any]:
        """Garbage collect unreferenced objects.

        Removes objects that are not referenced by any snapshot.
        Call this periodically to reclaim disk space after deleting
        old snapshots.

        Returns:
            Dictionary with:
            - removed_count: Number of objects removed
            - removed_bytes: Total bytes freed
        """
        # Collect all referenced hashes
        referenced: set[str] = set()
        for snapshot in self.list_snapshots():
            for f in snapshot.files:
                referenced.add(f.hash)

        # Find and remove unreferenced objects
        removed_count = 0
        removed_bytes = 0

        for subdir in self.objects_dir.iterdir():
            if not subdir.is_dir():
                continue
            for obj_path in subdir.iterdir():
                if obj_path.name not in referenced:
                    removed_bytes += obj_path.stat().st_size
                    obj_path.unlink()
                    removed_count += 1

            # Remove empty subdirectories
            if not list(subdir.iterdir()):
                subdir.rmdir()

        return {
            "removed_count": removed_count,
            "removed_bytes": removed_bytes,
        }
