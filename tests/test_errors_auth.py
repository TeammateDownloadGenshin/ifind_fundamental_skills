import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ifind_fundamentals.auth import load_credentials
from ifind_fundamentals.client import IFindClient
from ifind_fundamentals.errors import CredentialError, IFindSDKMissingError, QueryError, ResolverError
from ifind_fundamentals.resolver import resolve_security


class ErrorAuthTests(unittest.TestCase):
    def test_credentials_two_line_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "user_name_password.txt"
            path.write_text("user@example.com\nsecret\n", encoding="utf-8")

            with patch.dict(os.environ, {}, clear=True):
                creds = load_credentials(path)

        self.assertEqual(creds.username, "user@example.com")
        self.assertEqual(creds.password, "secret")

    def test_credentials_missing_file_has_safe_message(self):
        with tempfile.TemporaryDirectory() as tmpdir, patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(CredentialError) as ctx:
                load_credentials(Path(tmpdir) / "missing.txt")

        self.assertNotIn("secret", str(ctx.exception).lower())
        self.assertNotIn("user@example.com", str(ctx.exception).lower())

    def test_missing_ifind_sdk_error_is_clear(self):
        if importlib.util.find_spec("iFinDPy"):
            self.skipTest("iFinDPy is installed in this environment.")
        client = IFindClient()

        with self.assertRaises(IFindSDKMissingError) as ctx:
            client.login()

        self.assertIn("iFinDPy SDK is not installed", str(ctx.exception))

    def test_installed_sdk_login_failure_stays_safe(self):
        if not importlib.util.find_spec("iFinDPy"):
            self.skipTest("iFinDPy is not installed in this environment.")
        client = IFindClient()

        with self.assertRaises(QueryError) as ctx:
            client.login()

        self.assertIn("iFind login failed with error code", str(ctx.exception))

    def test_bad_ticker_rejected(self):
        with self.assertRaises(ResolverError):
            resolve_security(ticker="600519")


if __name__ == "__main__":
    unittest.main()
