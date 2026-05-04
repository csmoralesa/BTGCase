class UserNotFoundError(Exception):
    pass


class UserEmailAlreadyExistsError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class BookNotFoundError(Exception):
    pass


class BookIsbnAlreadyExistsError(Exception):
    pass


class BookUnavailableError(Exception):
    pass


class LoanNotFoundError(Exception):
    pass


class LoanAlreadyReturnedError(Exception):
    pass


class ActiveLoanLimitExceededError(Exception):
    pass


class LoanRenewalLimitExceededError(Exception):
    pass


class ReservationNotFoundError(Exception):
    pass


class ReservationAlreadyExistsError(Exception):
    pass


class ReservationAlreadyClosedError(Exception):
    pass
