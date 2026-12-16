"""Modele domenowe systemu przejazdów.

Zawiera enumeracje statusów i typów powiadomień, klasy reprezentujące
kierowcę, pasażera, powiadomienie, aktualizator trasy oraz przejazd
(będący podmiotem w wzorcu Observer).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

from app.domain.interfaces import (
    Observer,
    Subject,
    NotificationSender,
    RoutePlanner,
)
from app.domain.exceptions import (
    InvalidSeatCountException,
    PassengerNotFoundException,
    ReservationNotFoundException,
    RideNotModifiableException,
    SeatsBelowReservationCountException,
    UnauthorizedDriverException,
    NoSeatsAvailableException,
    DuplicateReservationException
)


class RideStatus(Enum):
    """Status przejazdu.

    Attributes:
        PLANNED: Przejazd zaplanowany i aktywny.
        CANCELLED: Przejazd anulowany przez kierowcę.
        FINISHED: Przejazd zakończony.

    """

    PLANNED = "planned"
    CANCELLED = "cancelled"
    FINISHED = "finished"


class NotificationType(Enum):
    """Typ zdarzenia, którego dotyczy powiadomienie.

    Attributes:
        NEW_RESERVATION: Nowa rezerwacja złożona przez pasażera.
        RESERVATION_ACCEPTED: Rezerwacja zaakceptowana przez kierowcę.
        RESERVATION_REJECTED: Rezerwacja odrzucona przez kierowcę.
        PASSENGER_RESIGNED: Pasażer zrezygnował z udziału w przejeździe.
        RIDE_EDITED: Kierowca zmienił dane przejazdu.
        RIDE_CANCELLED: Kierowca anulował przejazd.

    """

    NEW_RESERVATION = "new_reservation"
    RESERVATION_ACCEPTED = "reservation_accepted"
    RESERVATION_REJECTED = "reservation_rejected"
    PASSENGER_RESIGNED = "passenger_resigned"
    RIDE_EDITED = "ride_edited"
    RIDE_CANCELLED = "ride_cancelled"


@dataclass(frozen=True)
class Notification:
    """Niezmienne powiadomienie o zdarzeniu dotyczącym przejazdu.

    Attributes:
        type: Typ zdarzenia.
        content: Czytelna treść powiadomienia.
        timestamp: Moment utworzenia powiadomienia (domyślnie teraz).

    """

    type: NotificationType
    content: str
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass(frozen=True)
class RideSearchCriteria:
    """Klasa reprezentująca kryteria wyszukiwania przejazdów w systemie. Zawiera informacje o lokalizacji odbioru oraz uczelni docelowej."""
    pickup_location: str
    target_university: str

@dataclass(frozen=True)
class RideMatch:
    """Klasa reprezentująca wynik wyszukiwania przejazdu w systemie."""
    ride: Ride

@dataclass
class Driver(Observer):
    """Kierowca oferujący przejazd.

    Pełni rolę obserwatora w przejeździe — otrzymuje powiadomienia
    o nowych rezerwacjach i innych zdarzeniach.

    Attributes:
        id: Unikalny identyfikator kierowcy.
        name: Imię i nazwisko.
        email: Adres e-mail.
        pickup_location: Domyślne miejsce odbioru pasażerów.
        notification_sender: Kanał wysyłania powiadomień.

    """

    id: int
    name: str
    email: str
    pickup_location: str
    notification_sender: NotificationSender

    def update(self, ride: Ride, notification: Notification) -> None:
        """Metoda wywoływana, gdy obserwowany obiekt (przejazd) zmienia swój stan. Kierowca otrzymuje powiadomienie o zmianie stanu przejazdu.
        
        Args:
            ride: Obiekt przejazdu, którego stan uległ zmianie.
            notification: Obiekt powiadomienia, które ma zostać wysłane.
        """
        self.notification_sender.send_notification(self, notification)

    def __hash__(self) -> int:
        return hash(("Driver", self.id))

    def __eq__(self, other: Any) -> bool:
        return isinstance(other, Driver) and self.id == other.id


@dataclass
class Passenger(Observer):
    """Pasażer korzystający z przejazdu.

    Pełni rolę obserwatora w przejeździe po zaakceptowaniu rezerwacji.

    Attributes:
        id: Unikalny identyfikator pasażera.
        name: Imię i nazwisko.
        email: Adres e-mail.
        pickup_location: Miejsce odbioru pasażera.
        notification_sender: Kanał wysyłania powiadomień.

    """

    id: int
    name: str
    email: str
    pickup_location: str
    notification_sender: NotificationSender

    def update(self, ride: Ride, notification: Notification) -> None:
        """Metoda wywoływana, gdy obserwowany obiekt (przejazd) zmienia swój stan. Pasażer otrzymuje powiadomienie o zmianie stanu przejazdu.
        
        Args:
            ride: Obiekt przejazdu, którego stan uległ zmianie.
            notification: Obiekt powiadomienia, które ma zostać wysłane.
        """
        self.notification_sender.send_notification(self, notification)

    def __hash__(self) -> int:
        return hash(("Passenger", self.id))

    def __eq__(self, other: Any) -> bool:
        return isinstance(other, Passenger) and self.id == other.id


class RouteUpdater(Observer):
    """Obserwator przeliczający trasę przy zdarzeniach ją zmieniających.

    Nasłuchuje powiadomień typu ``RESERVATION_ACCEPTED``,
    ``PASSENGER_RESIGNED`` i ``RIDE_EDITED``. Dla tych zdarzeń wywołuje
    :class:`RoutePlanner` i zapisuje wynik do ``ride.route_schedule``.
    """

    TYPES_REQUIRING_RECALCULATION = {
        NotificationType.RESERVATION_ACCEPTED,
        NotificationType.PASSENGER_RESIGNED,
        NotificationType.RIDE_EDITED,
    }

    def __init__(self, route_planner: RoutePlanner) -> None:
        """Inicjalizuje obserwatora z podanym planerem tras.

        Args:
            route_planner: Obiekt realizujący obliczanie trasy.

        """
        self.route_planner = route_planner

    def update(self, ride: Ride, notification: Notification) -> None:
        """Przelicza trasę, jeśli typ powiadomienia tego wymaga.

        Args:
            ride: Przejazd, którego dotyczy powiadomienie.
            notification: Powiadomienie do sprawdzenia.

        """
        if notification.type in self.TYPES_REQUIRING_RECALCULATION:
            result = self.route_planner.calculate_route(ride)
            ride.route_schedule = result


class Ride(Subject):
    """Przejazd oferowany przez kierowcę.

    Klasa reprezentuje pojedynczy przejazd z miejsca startowego do
    uczelni docelowej. Pełni rolę podmiotu (Subject) w wzorcu Observer —
    powiadamia kierowcę, pasażerów i obserwatorów technicznych
    (np. :class:`RouteUpdater`) o zmianach stanu.

    Attributes:
        id: Unikalny identyfikator przejazdu.
        start_location: Miejsce startu przejazdu.
        target_university: Uczelnia docelowa.
        arrival_time: Planowany czas przyjazdu.
        no_of_seats: Maksymalna liczba miejsc.
        status: Aktualny status przejazdu.
        driver: Kierowca przypisany do przejazdu.
        route_schedule: Słownik z aktualnym planem trasy.
        observers: Lista zarejestrowanych obserwatorów.
        passengers: Lista zaakceptowanych pasażerów.
        pending_passengers: Lista pasażerów oczekujących na akceptację.

    """

    def __init__(
        self,
        id: int,
        start_location: str,
        target_university: str,
        arrival_time: datetime,
        no_of_seats: int,
        driver: Driver,
    ) -> None:
        """Tworzy nowy przejazd.

        Args:
            id: Unikalny identyfikator przejazdu.
            start_location: Miejsce startu.
            target_university: Uczelnia docelowa.
            arrival_time: Planowany czas przyjazdu.
            no_of_seats: Liczba miejsc (musi być > 0).
            driver: Kierowca przejazdu (rejestrowany jako obserwator).

        Raises:
            InvalidSeatCountException: Gdy ``no_of_seats`` nie jest dodatnie.

        """
        if no_of_seats <= 0:
            raise InvalidSeatCountException("Number of seats must be greater than zero.")

        self.id = id
        self.start_location = start_location
        self.target_university = target_university
        self.arrival_time = arrival_time
        self.no_of_seats = no_of_seats
        self.status = RideStatus.PLANNED
        self.driver = driver
        self.route_schedule: dict[str, Any] = {}

        self.observers: list[Observer] = []
        self.passengers: list[Passenger] = []
        self.pending_passengers: list[Passenger] = []

        if driver is not None:
            self.add_observer(driver)

    @property
    def reserved_seats(self) -> int:
        """Zwraca liczbę zarezerwowanych miejsc w przejeździe, uwzględniając zarówno pasażerów, którzy już dołączyli do przejazdu, jak i tych, którzy mają oczekujące rezerwacje."""
        return len(self.passengers) + len(self.pending_passengers)

    @property
    def available_seats(self) -> int:
        """Zwraca liczbę dostępnych miejsc w przejeździe, obliczoną jako różnicę między całkowitą liczbą miejsc a liczbą zarezerwowanych miejsc."""
        return self.no_of_seats - self.reserved_seats

    def add_observer(self, observer: Observer) -> None:
        """Rejestruje obserwatora (bez duplikatów).

        Args:
            observer: Obserwator do dodania.

        """
        if observer not in self.observers:
            self.observers.append(observer)

    def remove_observer(self, observer: Observer) -> None:
        """Wyrejestrowuje obserwatora, jeśli był zarejestrowany.

        Args:
            observer: Obserwator do usunięcia.

        """
        if observer in self.observers:
            self.observers.remove(observer)

    def notify_observers(
        self,
        notification: Notification,
        excluded: set[Observer] | None = None,
    ) -> None:
        """Powiadamia wszystkich obserwatorów poza wykluczonymi.

        Args:
            notification: Powiadomienie do rozesłania.
            excluded: Zbiór obserwatorów pomijanych przy powiadamianiu.

        """
        excluded_set = excluded or set()
        for observer in list(self.observers):
            if observer in excluded_set:
                continue
            observer.update(self, notification)

    def _check_driver(self, driver: Driver) -> None:
        if self.driver != driver:
            raise UnauthorizedDriverException("Tylko kierowca może wykonać tę czynność.")

    def _check_operation_allowed(self) -> None:
        if self.status != RideStatus.PLANNED:
            raise RideNotModifiableException(
                f"Działanie niedozwolone, gdy przejazd ma status {self.status.value}."
            )

    def submit_reservation(self, passenger: Passenger) -> None:
        """Składa rezerwację miejsca w przejeździe.

        Dodaje pasażera do listy oczekujących i wysyła kierowcy
        powiadomienie typu ``NEW_RESERVATION``. Rezerwacja nie jest
        jeszcze zaakceptowana — wymaga wywołania :meth:`add_passenger`.

        Args:
            passenger: Pasażer składający rezerwację.

        Raises:
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.
            NoSeatsAvailableException: Gdy brak wolnych miejsc.
            DuplicateReservationException: Gdy pasażer już złożył rezerwację
                lub jest członkiem przejazdu.

        """
        self._check_operation_allowed()
        if self.available_seats <= 0:
            raise NoSeatsAvailableException("Brak dostępnych miejsc w tym przejeździe.")
        if passenger in self.pending_passengers or passenger in self.passengers:
            raise DuplicateReservationException(
                "Pasażer już złożył rezerwację lub jest już członkiem tego przejazdu."
                )

        self.pending_passengers.append(passenger)
        if self.driver is not None:
            notification = Notification(
                type=NotificationType.NEW_RESERVATION,
                content=(
                    f"Nowa rezerwacja od {passenger.name} "
                    f"(miejsce odbioru: {passenger.pickup_location})."
                ),
            )
            self.driver.update(self, notification)

    def add_passenger(self, passenger: Passenger) -> None:
        """Akceptuje pasażera w przejeździe.

        Dodaje pasażera do listy członków, rejestruje go jako
        obserwatora i powiadamia go oraz pozostałych obserwatorów
        (z wyłączeniem kierowcy i samego pasażera) o akceptacji.

        Args:
            passenger: Pasażer do zaakceptowania.

        Raises:
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.
            NoSeatsAvailableException: Gdy brak wolnych miejsc.

        """
        self._check_operation_allowed()
        effective_reserved_seats = self.reserved_seats
        if passenger in self.pending_passengers:
            effective_reserved_seats -= 1
        if effective_reserved_seats >= self.no_of_seats:
            raise NoSeatsAvailableException("Brak dostępnych miejsc w tym przejeździe.")
        if passenger not in self.passengers:
            self.passengers.append(passenger)
            self.add_observer(passenger)
            if passenger in self.pending_passengers:
                self.pending_passengers.remove(passenger)

            accepted_notification = Notification(
                type=NotificationType.RESERVATION_ACCEPTED,
                content=(
                    f"Twoja rezerwacja na przejazd {self.id} "
                    f"({self.start_location} -> {self.target_university}) "
                    f"została zaakceptowana."
                ),
            )
            passenger.update(self, accepted_notification)

            accepted_observers_notification = Notification(
                type=NotificationType.RESERVATION_ACCEPTED,
                content=(
                    f"Rezerwacja pasażera {passenger.name} na przejazd "
                    f"{self.id} ({self.start_location} -> "
                    f"{self.target_university}) została zaakceptowana."
                ),
            )
            self.notify_observers(
                accepted_observers_notification,
                excluded={self.driver, passenger},
            )

    def reject_reservation(self, passenger: Passenger) -> None:
        """Odrzuca oczekującą rezerwację pasażera.

        Args:
            passenger: Pasażer, którego rezerwacja jest odrzucana.

        Raises:
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.
            ReservationNotFoundException: Gdy pasażer nie ma oczekującej rezerwacji.
        """
        self._check_operation_allowed()
        if passenger not in self.pending_passengers:
            raise ReservationNotFoundException("Brak oczekującej rezerwacji od tego pasażera.")

        self.pending_passengers.remove(passenger)
        notification = Notification(
            type=NotificationType.RESERVATION_REJECTED,
            content=(
                f"Twoja rezerwacja na przejazd {self.id} "
                f"({self.start_location} -> {self.target_university}) "
                f"została odrzucona."
            ),
        )
        passenger.update(self, notification)

    def remove_passenger(self, passenger: Passenger) -> None:
        """Usuwa pasażera z przejazdu.

        Pasażer zostaje wyrejestrowany z listy obserwatorów, a pozostali
        obserwatorzy otrzymują powiadomienie ``PASSENGER_RESIGNED``.

        Args:
            passenger: Pasażer do usunięcia.

        Raises:
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.
            PassengerNotFoundException: Gdy pasażer nie jest członkiem przejazdu.

        """
        self._check_operation_allowed()
        if passenger not in self.passengers:
            raise PassengerNotFoundException("Pasażer nie jest członkiem tego przejazdu.")

        self.passengers.remove(passenger)
        self.remove_observer(passenger)

        notification = Notification(
            type=NotificationType.PASSENGER_RESIGNED,
            content=(
                f"{passenger.name} zrezygnował z udziału w przejeździe "
                f"{self.id} ({self.start_location} -> "
                f"{self.target_university})."
            ),
        )
        self.notify_observers(notification, excluded={passenger})

    def edit_ride(self, driver: Driver, new_data: dict[str, Any]) -> None:
        """Modyfikuje dane przejazdu.

        Args:
            driver: Kierowca uprawniony do edycji (musi być właścicielem).
            new_data: Słownik z nowymi wartościami pól. Rozpoznawane klucze:
                ``start_location``, ``target_university``, ``arrival_time``,
                ``no_of_seats``.

        Raises:
            UnauthorizedDriverException: Gdy ``driver`` nie jest kierowcą przejazdu.
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.
            InvalidSeatCountException: Gdy nowa liczba miejsc jest niedodatnia.
            SeatsBelowReservationCountException: Gdy nowa liczba miejsc jest
                mniejsza niż liczba zajętych i oczekujących miejsc.

        """
        self._check_driver(driver)
        self._check_operation_allowed()

        if "no_of_seats" in new_data:
            new_no_of_seats = new_data["no_of_seats"]
            if new_no_of_seats <= 0:
                raise InvalidSeatCountException("Liczba miejsc musi być większa od zera.")
            if new_no_of_seats < self.reserved_seats:
                raise SeatsBelowReservationCountException("Nie można zmniejszyć liczby miejsc poniżej liczby pasażerów i oczekujących rezerwacji.")

        if "start_location" in new_data:
            self.start_location = new_data["start_location"]
        if "target_university" in new_data:
            self.target_university = new_data["target_university"]
        if "arrival_time" in new_data:
            self.arrival_time = new_data["arrival_time"]
        if "no_of_seats" in new_data:
            self.no_of_seats = new_no_of_seats

        notification = Notification(
            type=NotificationType.RIDE_EDITED,
            content=(
                f"Kierowca {driver.name} zmienił szczegóły przejazdu "
                f"{self.id} ({self.start_location} -> "
                f"{self.target_university})."
            ),
        )
        self.notify_observers(notification, excluded={driver})

    def cancel_ride(self, driver: Driver) -> None:
        """Anuluje przejazd.

        Ustawia status na ``CANCELLED`` i powiadamia wszystkich
        obserwatorów poza kierowcą.

        Args:
            driver: Kierowca uprawniony do anulowania (musi być właścicielem).

        Raises:
            UnauthorizedDriverException: Gdy ``driver`` nie jest kierowcą przejazdu.
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.

        """
        self._check_driver(driver)
        self._check_operation_allowed()

        self.status = RideStatus.CANCELLED

        notification = Notification(
            type=NotificationType.RIDE_CANCELLED,
            content=(
                f"Kierowca {driver.name} anulował przejazd {self.id} "
                f"({self.start_location} -> {self.target_university})."
            ),
        )
        self.notify_observers(notification, excluded={driver})