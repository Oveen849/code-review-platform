import pytest

from github_scanner import download_zip


def test_rejects_non_github_link():
    with pytest.raises(ValueError):
        download_zip("https://example.com/owner/repo")