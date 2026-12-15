"""Wyjątki dotyczące domeny aplikacji."""

class DomainException(Exception):
    """Klasa bazowa dla wszystkich wyjątków dotyczących domeny aplikacji."""
    pass

class InvalidSeatCountException(DomainException):
    """Wyjątek zgłaszany, gdy podana liczba miejsc w pojeździe jest nieprawidłowa (np. mniejsza niż 1)."""
    pass

class SeatsBelowReservationCountException(DomainException):
    """Wyjątek zgłaszany, gdy liczba miejsc w pojeździe jest mniejsza niż liczba już złożonych rezerwacji."""
    pass

class UnauthorizedDriverException(DomainException):
    """Wyjątek zgłaszany, gdy kierowca próbuje wykonać operację na przejeździe, do którego nie ma uprawnień."""
    pass

class RideNotModifiableException(DomainException):
    """Wyjątek zgłaszany, gdy przejazd nie jest w stanie umożliwiającym modyfikację."""
    pass

class NoSeatsAvailableException(DomainException):
    """Wyjątek zgłaszany, gdy nie ma już dostępnych miejsc w pojeździe."""
    pass

class DuplicateReservationException(DomainException):
    """Wyjątek zgłaszany, gdy pasażer próbuje złożyć rezerwację na przejazd, do którego już złożył rezerwację."""
    pass

class ReservationNotFoundException(DomainException):
    """Wyjątek zgłaszany, gdy próbuje się odrzucić rezerwację, która nie istnieje."""
    pass

class PassengerNotFoundException(DomainException):
    """Wyjątek zgłaszany, gdy próbuje się usunąć pasażera z przejazdu, który nie jest jego uczestnikiem."""
    pass

class RideNotFoundException(DomainException):
    """Wyjątek zgłaszany, gdy próbuje się uzyskać dostęp do przejazdu, który nie istnieje."""
    pass

class RideAlreadyExistsException(DomainException):
    """Wyjątek zgłaszany, gdy próbuje się dodać przejazd, który już istnieje w systemie."""
    pass

class InvalidSearchCriteriaException(DomainException):
    """Wyjątek zgłaszany, gdy kryteria wyszukiwania przejazdów są nieprawidłowe (np. brak lokalizacji odbioru lub uniwersytetu docelowego)."""
    pass