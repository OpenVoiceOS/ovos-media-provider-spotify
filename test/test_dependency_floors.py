"""The dependency floors exclude the releases that this package cannot use."""
import tomllib
from pathlib import Path

import pytest
from packaging.requirements import Requirement

PYPROJECT = Path(__file__).parents[1] / "pyproject.toml"


def _declared():
    lines = tomllib.loads(PYPROJECT.read_text())["project"]["dependencies"]
    return {r.name: r.specifier for r in map(Requirement, lines)}


@pytest.mark.parametrize("name, release", [
    # has no get_oauth_token
    pytest.param("ovos-utils", "0.4.1", marks=pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="ovos-media-provider-spotify#8")),
    # refuses a number in Release.extra, and runtime_ms is a number
    pytest.param("mediavocab", "1.0.1a1", marks=pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="ovos-media-provider-spotify#11")),
])
def test_the_floor_excludes_a_release_that_does_not_work(name, release):
    assert not _declared()[name].contains(release, prereleases=True)
