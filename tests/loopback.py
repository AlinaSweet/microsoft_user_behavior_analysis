"""Keep local-only port restrictions visible without weakening CI."""

import os
import socket
import unittest


def require_loopback() -> None:
    """Probe the local socket only when a restricted developer opts in.

    Raises:
        unittest.SkipTest: This host forbids binding even a local random port.
    """
    if os.environ.get("CI") or os.environ.get("UBA_PORTABLE_TESTS") != "1":
        return
    with socket.socket() as probe:
        try:
            probe.bind(("127.0.0.1", 0))
        except PermissionError as error:
            raise unittest.SkipTest("Loopback binding denied by host") from error
