"""Project-specific exceptions with safe messages."""


class IFindFundamentalsError(Exception):
    """Base exception for the iFind fundamentals skill."""


class CredentialError(IFindFundamentalsError):
    """Raised when credentials are missing or malformed."""


class IFindSDKMissingError(IFindFundamentalsError):
    """Raised when the local iFinDPy SDK is not installed."""


class QueryError(IFindFundamentalsError):
    """Raised when iFind returns an error or unusable payload."""


class ResolverError(IFindFundamentalsError):
    """Raised when company/ticker resolution fails."""


class FieldNotMappedError(IFindFundamentalsError):
    """Raised when a whitelisted field has no confirmed iFind code."""
