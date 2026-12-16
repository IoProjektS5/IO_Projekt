"""Wyjątki domenowe systemu przejazdów.

Wszystkie dziedziczą po :class:`DomainException`, co pozwala warstwie
aplikacyjnej łapać je jednym ``except DomainException``.
"""


class DomainException(Exception):
    """Klasa bazowa dla wszystkich wyjątków dotyczących domeny aplikacji."""
    pass

class InvalidSeatCountException(DomainException):
    """Liczba miejsc jest niedodatnia lub nieprawidłowa."""


class SeatsBelowReservationCountException(DomainException):
    """Nowa liczba miejsc jest mniejsza niż liczba zajętych i oczekujących miejsc."""


class UnauthorizedDriverException(DomainException):
    """Operację próbuje wykonać osoba, która nie jest kierowcą przejazdu."""


class RideNotModifiableException(DomainException):
    """Operacja niedozwolona, gdy przejazd nie ma statusu ``PLANNED``."""


class NoSeatsAvailableException(DomainException):
    """Brak wolnych miejsc w przejeździe."""


class DuplicateReservationException(DomainException):
    """Pasażer już złożył rezerwację lub jest członkiem przejazdu."""


class ReservationNotFoundException(DomainException):
    """Brak oczekującej rezerwacji od wskazanego pasażera."""


class PassengerNotFoundException(DomainException):
    """Pasażer nie jest członkiem tego przejazdu."""


class RideNotFoundException(DomainException):
    """Przejazd nie istnieje w systemie."""


class RideAlreadyExistsException(DomainException):
    """Przejazd o podanym identyfikatorze już istnieje w systemie."""
    pass

class InvalidSearchCriteriaException(DomainException):
    """Wyjątek zgłaszany, gdy kryteria wyszukiwania przejazdów są nieprawidłowe (np. brak lokalizacji odbioru lub uniwersytetu docelowego)."""
    pass
