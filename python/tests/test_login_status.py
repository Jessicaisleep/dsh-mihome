"""Login status must be answered from stored credentials, not a live cloud probe."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.service import MijiaService


class NoNetworkApi:
    def __init__(self, auth_data):
        self.auth_data = auth_data

    @property
    def available(self):
        raise AssertionError("login_status must not perform a network check")


class LoginStatusTests(unittest.TestCase):
    def service(self, auth_data):
        svc = MijiaService.__new__(MijiaService)
        svc._api = NoNetworkApi(auth_data)
        return svc

    def test_local_credentials_are_enough(self):
        data = {key: "x" for key in ("ua", "ssecurity", "userId", "cUserId", "serviceToken")}
        self.assertTrue(self.service(data).login_status())

    def test_missing_required_credential_is_logged_out(self):
        self.assertFalse(self.service({"ua": "x"}).login_status())
        self.assertFalse(self.service(None).login_status())


if __name__ == "__main__":
    unittest.main()
