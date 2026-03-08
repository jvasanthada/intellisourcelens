class IntelliSourceLensError(Exception):
    """Base exception for intellisourcelens."""


class DataValidationError(IntelliSourceLensError):
    """Raised when input data is invalid."""


class AnalyticsError(IntelliSourceLensError):
    """Raised when analytics computation fails."""
