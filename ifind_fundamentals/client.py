"""Thin, lazy wrapper around local iFinDPy."""

from __future__ import annotations

from typing import Any

import pandas as pd

from .auth import Credentials, load_credentials
from .errors import IFindSDKMissingError, QueryError


class IFindClient:
    """iFind local SDK client.

    The SDK is imported only when a query/login is attempted so tests and
    static validation work on machines without iFinDPy installed.
    """

    def __init__(self, credentials: Credentials | None = None) -> None:
        self.credentials = credentials
        self._logged_in = False
        self._ths: dict[str, Any] | None = None

    def login(self) -> None:
        if self._logged_in:
            return
        self._ensure_sdk()
        credentials = self.credentials or load_credentials()
        result = self._ths["login"](credentials.username, credentials.password)
        if result in {0, -201}:
            self._logged_in = True
            return
        raise QueryError(self._format_error("iFind login failed", result))

    def logout(self) -> None:
        if not self._logged_in:
            return
        self._ensure_sdk()
        self._ths["logout"]()
        self._logged_in = False

    def query_basic_data(self, tickers: list[str], fields: list[str], params: str) -> pd.DataFrame:
        self._ensure_login()
        result = self._ths["bd"](",".join(tickers), ",".join(fields), params)
        return self._dataframe_or_error(result, "basic data")

    def query_realtime(self, tickers: list[str], fields: list[str]) -> pd.DataFrame:
        self._ensure_login()
        result = self._ths["rq"](",".join(tickers), ",".join(fields))
        return self._dataframe_or_error(result, "realtime quotes")

    def _ensure_login(self) -> None:
        if not self._logged_in:
            self.login()

    def _ensure_sdk(self) -> None:
        if self._ths is not None:
            return
        try:
            from iFinDPy import (
                THS_BD,
                THS_GetErrorInfo,
                THS_RQ,
                THS_iFinDLogin,
                THS_iFinDLogout,
            )
        except ImportError as exc:
            raise IFindSDKMissingError(
                "Local iFinDPy SDK is not installed. Install iFinDPy from the licensed "
                "iFind/同花顺 QuantAPI package before running live queries."
            ) from exc

        self._ths = {
            "login": THS_iFinDLogin,
            "logout": THS_iFinDLogout,
            "bd": THS_BD,
            "error_info": THS_GetErrorInfo,
            "rq": THS_RQ,
        }

    def _dataframe_or_error(self, result: Any, label: str) -> pd.DataFrame:
        data = getattr(result, "data", None)
        if data is not None:
            if isinstance(data, pd.DataFrame):
                return data
            return pd.DataFrame(data)
        code = getattr(result, "errorcode", -1)
        errmsg = getattr(result, "errmsg", "")
        raise QueryError(self._format_error(f"iFind {label} query failed", code, errmsg))

    def _format_error(self, prefix: str, code: int, errmsg: str = "") -> str:
        if errmsg:
            return f"{prefix} with error code {code}: {errmsg}"
        if self._ths and self._ths.get("error_info"):
            try:
                info = self._ths["error_info"](code)
                if isinstance(info, dict) and info.get("errmsg"):
                    return f"{prefix} with error code {code}: {info['errmsg']}"
            except Exception:
                pass
        return f"{prefix} with error code {code}."

    def __enter__(self) -> "IFindClient":
        self.login()
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.logout()
