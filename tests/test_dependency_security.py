"""Keep the real install metadata and classic lock behavior security-pinned."""

from importlib.metadata import metadata, version
from pathlib import Path

from combo_lock import ComboLock
from packaging.requirements import Requirement


def test_wheel_metadata_selects_lock_pair_by_python() -> None:
    """Check the installed graph as well as the markers for other interpreters."""
    from packaging.version import Version

    requirements = [
        Requirement(value)
        for value in metadata("hivemind-core").get_all("Requires-Dist", [])
    ]
    assert all(item.url is None for item in requirements)
    locks = [item for item in requirements if item.name == "filelock"]
    assert len(locks) == 2
    for python in ("3.10", "3.11", "3.13", "3.14"):
        env = {"python_version": python, "python_full_version": python + ".0"}
        lock, = [item for item in locks if item.marker.evaluate(env)]
        expected = "==3.20.3" if python == "3.10" else "<5,>=4.5.1"
        assert str(lock.specifier) == expected
    for item in requirements:
        if item.name in {"filelock", "combo-lock"} and item.marker.evaluate():
            assert Version(version(item.name)) in item.specifier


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

