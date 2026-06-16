from dataclasses import dataclass


@dataclass
class User:
    """A News-app credential pair.

    Construction is pure — credentials are resolved by fixtures (see the root
    ``conftest.py``), not read from disk here.
    """

    login: str
    password: str
