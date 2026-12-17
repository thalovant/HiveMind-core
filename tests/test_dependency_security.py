"""Keep the real install metadata and classic lock behavior security-pinned."""

from importlib.metadata import metadata, version
from pathlib import Path

from combo_lock import ComboLock
from packaging.requirements import Requirement


def test_wheel_metadata_requires_patched_locks() -> None:
    """Require the same patched pair on every supported interpreter."""
    from packaging.version import Version

    package = metadata("hivemind-core")
    assert package["Requires-Python"] == ">=3.11"
    requirements = [Requirement(value) for value in package.get_all("Requires-Dist", [])]
    assert all(item.url is None for item in requirements)
    for expected in ("filelock>=4.5.1,<5", "combo-lock>=0.3.2,<0.4"):
        lock = Requirement(expected)
        assert [item for item in requirements if item.name == lock.name] == [lock]
        assert Version(version(lock.name)) in lock.specifier


def test_combo_lock_excludes_other_instances_and_releases(tmp_path: Path) -> None:
    """The selected filelock must preserve the API used by transitive consumers."""
    held = ComboLock(tmp_path / "dependency.lock")
    contender = ComboLock(tmp_path / "dependency.lock")
    with held:
        assert contender.acquire(blocking=False) is False
    assert contender.acquire(blocking=False) is True
    contender.release()


def test_legacy_client_api_support_is_explicit() -> None:
    """The legacy fork must reject the manager that removed its Client API."""
    requirements = [
        Requirement(value)
        for value in metadata("hivemind-core").get_all("Requires-Dist", [])
    ]
    selected = next(item for item in requirements if item.name == "hivemind-plugin-manager")
    assert selected.specifier.contains("0.8.0a1", prereleases=True)
    assert selected.specifier.contains("0.8.0a3", prereleases=True)
    assert not selected.specifier.contains("0.9.0a1", prereleases=True)
    assert not selected.specifier.contains("0.10.0a1", prereleases=True)

