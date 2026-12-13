"""Fetch an immutable DTU release. Existing files are read-only inputs."""

from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

DOI = "10.11583/dtu.28106633.v1"
RELEASE = "dtu-28106633-v1"
# Figshare file IDs and SHA-256 digests of the v1 downloads. At initial
# acquisition each file also matched the publisher's MD5 in the version API.
FILES = {
    "a_eems.zip": (51518081, "5a2f392182658df8b236983b8faab6b68da4676883fb449db7f8547fc18a168a"),
    "b_metadata.ods": (51518084, "f6e2df2b93010d557f1d186479576823e02eb48fa541b8e952f3f53130c1bab9"),
    "readme.txt": (51518186, "c76c96594c221897a7ba5dda8db189fc9c0d82eddbf045909904b69858fafc34"),
}


def verify(path: Path, expected: str) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"Missing {path}. Run python -m aerochemical --download.")
    actual = sha256(path.read_bytes()).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path} ({actual}). Preserve and inspect the file.")


def prepare_files(directory: Path, *, download: bool = False) -> None:
    """Check all three files. Only request absent files when explicitly enabled."""
    for name, (file_id, expected) in FILES.items():
        path = directory / name
        if download and not path.exists():
            directory.mkdir(parents=True, exist_ok=True)
            url = f"https://ndownloader.figshare.com/files/{file_id}"
            with NamedTemporaryFile(dir=directory, delete=False) as tmp:
                partial = Path(tmp.name)
            try:
                with urlopen(url, timeout=90) as response:
                    partial.write_bytes(response.read())
                verify(partial, expected)
                # A hard link creates the final name only if it is still absent.
                path.hardlink_to(partial)
            except OSError as exc:
                raise OSError(f"Could not save {url} to {path}. See data/DATA_SOURCES.md. {exc}") from exc
            finally:
                partial.unlink(missing_ok=True)
        verify(path, expected)
