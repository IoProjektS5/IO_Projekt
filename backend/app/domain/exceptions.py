class DomainException(Exception):
    pass

class InvalidSeatCountException(DomainException):
    pass

class SeatsBelowReservationCountException(DomainException):
    pass

class UnauthorizedDriverException(DomainException):
    pass

class RideNotModifiableException(DomainException):
    pass

class NoSeatsAvailableException(DomainException):
    pass

class DuplicateReservationException(DomainException):
    pass

class ReservationNotFoundException(DomainException):
    pass

class PassengerNotFoundException(DomainException):
    pass

class RideNotFoundException(DomainException):
    pass

class RideAlreadyExistsException(DomainException):
    pass

class InvalidSearchCriteriaException(DomainException):
    pass