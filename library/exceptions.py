"""Custom exceptions so callers can handle each failure clearly."""


class LibraryError(Exception):
    """Base class for all library errors."""


class InvalidInput(LibraryError):
    pass


class DuplicateError(LibraryError):
    pass


class BookNotFound(LibraryError):
    pass


class MemberNotFound(LibraryError):
    pass


class LoanNotFound(LibraryError):
    pass


class NoCopiesAvailable(LibraryError):
    pass


class LoanLimitReached(LibraryError):
    pass
