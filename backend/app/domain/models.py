"""Główne modele domenowe dla systemu zarządzania przejazdami w aplikacji. Zawiera definicje klas reprezentujących przejazdy, kierowców, pasażerów, powiadomienia oraz kryteria wyszukiwania przejazdów."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

from app.domain.interfaces import (
    Observer,
    Subject,
    NotificationSender,
    RoutePlanner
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
    """Enum reprezentujący status przejazdu."""
    PLANNED = "planned"
    CANCELLED = "cancelled"
    FINISHED = "finished"

class NotificationType(Enum):
    """Enum reprezentujący typ powiadomienia w systemie."""
    NEW_RESERVATION = "new_reservation"
    RESERVATION_ACCEPTED = "reservation_accepted"
    RESERVATION_REJECTED = "reservation_rejected"
    PASSENGER_RESIGNED = "passenger_resigned"
    RIDE_EDITED = "ride_edited"
    RIDE_CANCELLED = "ride_cancelled"


@dataclass(frozen=True)
class Notification:
    """Klasa reprezentująca powiadomienie w systemie. Zawiera informacje o typie powiadomienia, jego treści oraz czasie utworzenia."""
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
    """Klasa reprezentująca kierowcę w systemie. Zawiera informacje o kierowcy, jego danych kontaktowych oraz sposobie powiadamiania."""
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
    """Klasa reprezentująca pasażera w systemie. Zawiera informacje o pasażerze, jego danych kontaktowych oraz sposobie powiadamiania."""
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
    """Klasa odpowiedzialna za aktualizację tras przejazdów w odpowiedzi na zmiany w stanie systemu."""
    TYPES_REQUIRING_RECALCULATION = {
        NotificationType.RESERVATION_ACCEPTED,
        NotificationType.PASSENGER_RESIGNED,
        NotificationType.RIDE_EDITED,
    }

    def __init__(self, route_planner: RoutePlanner) -> None:
        """Inicjalizuje obiekt RouteUpdater z planistą tras, który będzie używany do obliczania tras przejazdów.
        
        Args:
            route_planner: Obiekt implementujący interfejs RoutePlanner, który będzie używany do obliczania tras przejazdów.
        """
        self.route_planner = route_planner

    def update(self, ride: Ride, notification: Notification) -> None:
        """Metoda wywoływana, gdy obserwowany obiekt (przejazd) zmienia swój stan. Jeśli typ powiadomienia wymaga przeliczenia trasy, aktualizuje trasę przejazdu.
        
        Args:
            ride: Obiekt przejazdu, którego stan uległ zmianie.
            notification: Obiekt powiadomienia, które ma zostać wysłane.
        """
        if notification.type in self.TYPES_REQUIRING_RECALCULATION:
            result = self.route_planner.calculate_route(ride)
            ride.route_schedule = result

class Ride(Subject):
    """Klasa reprezentująca przejazd w systemie. Zawiera informacje o przejeździe, jego statusie, kierowcy, pasażerach oraz metodach do zarządzania rezerwacjami i powiadomieniami."""
    def __init__(
            self,
            id: int,
            start_location: str,
            target_university: str,
            arrival_time: datetime,
            no_of_seats: int,
            driver: Driver
    ) -> None:
        """Inicjalizuje obiekt Ride z podanymi danymi przejazdu, kierowcą oraz liczbą miejsc.
        
        Args:
            id: Unikalny identyfikator przejazdu.
            start_location: Początkowa lokalizacja przejazdu.
            target_university: Uniwersytet docelowy.
            arrival_time: Czas przybycia do uniwersytetu.
            no_of_seats: Liczba dostępnych miejsc w przejazdzie.
            driver: Kierowca, który będzie kierował przejazdem.

        Raises:
            InvalidSeatCountException: Jeśli podana liczba miejsc jest mniejsza lub równa zero.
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
        """Dodaje obserwatora do listy obserwatorów przejazdu. Obserwator będzie powiadamiany o zmianach w stanie przejazdu.
        
        Args:
            observer: Obiekt implementujący interfejs Observer, który ma zostać dodany do listy obserwatorów przejazdu.
        """
        if observer not in self.observers:
            self.observers.append(observer)

    def remove_observer(self, observer: Observer) -> None:
        """Usuwa obserwatora z listy obserwatorów przejazdu.
        
        Args:
            observer: Obiekt implementujący interfejs Observer, który ma zostać usunięty z listy obserwatorów przejazdu.
        """
        if observer in self.observers:
            self.observers.remove(observer)

    def notify_observers(self, notification: Notification, excluded: set[Observer] | None = None) -> None:
        """Powiadamia wszystkich obserwatorów o zmianach w stanie przejazdu, z wyjątkiem tych, którzy zostali wykluczeni.
        
        Args:
            notification: Obiekt powiadomienia, który ma zostać przekazany obserwatorom.
            excluded: Zbiór obserwatorów, którzy mają zostać wykluczeni z powiadomień. Domyślnie None.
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
            raise RideNotModifiableException(f"Działanie niedozwolone, gdy przejazd ma status {self.status.value}.")

    def submit_reservation(self, passenger: Passenger) -> None:
        """Składa rezerwację na dołączenie do przejazdu dla pasażera.
        
        Args:
            passenger: Pasażer, który składa rezerwację na przejazd.

        Raises:
            NoSeatsAvailableException: Jeśli nie ma dostępnych miejsc w przejeździe.
            DuplicateReservationException: Jeśli pasażer już złożył rezerwację lub jest już członkiem przejazdu.
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym składanie rezerwacji.
        """
        self._check_operation_allowed()
        if self.available_seats <= 0:
            raise NoSeatsAvailableException("Brak dostępnych miejsc w tym przejeździe.")
        if passenger in self.pending_passengers or passenger in self.passengers:
            raise DuplicateReservationException("Pasażer już złożył rezerwację lub jest już członkiem tego przejazdu.")

        self.pending_passengers.append(passenger)
        if self.driver is not None:
            notification = Notification(
                type=NotificationType.NEW_RESERVATION,
                content=f"Nowa rezerwacja od {passenger.name} (miejsce odbioru: {passenger.pickup_location})."
            )
            self.driver.update(self, notification)

    def add_passenger(self, passenger: Passenger) -> None:
        """Dodaje pasażera do przejazdu, akceptując jego rezerwację.

        Args:
            passenger: Pasażer, który ma zostać dodany do przejazdu.

        Raises:
            NoSeatsAvailableException: Jeśli nie ma dostępnych miejsc w przejeździe.
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym dodanie pasażera.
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
                content=f"Twoja rezerwacja na przejazd {self.id} ({self.start_location} -> {self.target_university}) została zaakceptowana."
            )
            passenger.update(self, accepted_notification)

            accepted_observers_notification = Notification(
                type=NotificationType.RESERVATION_ACCEPTED,
                content=f"Rezerwacja pasażera {passenger.name} na przejazd {self.id} ({self.start_location} -> {self.target_university}) została zaakceptowana."
            )
            self.notify_observers(accepted_observers_notification, excluded={self.driver, passenger})

    def reject_reservation(self, passenger: Passenger) -> None:
        """Odrzuca rezerwację pasażera na przejazd.

        Args:
            passenger: Pasażer, którego rezerwacja ma zostać odrzucona.

        Raises:
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym odrzucenie rezerwacji.
            ReservationNotFoundException: Jeśli pasażer nie ma oczekującej rezerwacji na przejazd.
        """
        self._check_operation_allowed()
        if passenger not in self.pending_passengers:
            raise ReservationNotFoundException("Brak oczekującej rezerwacji od tego pasażera.")

        self.pending_passengers.remove(passenger)
        notification = Notification(
            type=NotificationType.RESERVATION_REJECTED,
            content=f"Twoja rezerwacja na przejazd {self.id} ({self.start_location} -> {self.target_university}) została odrzucona."
        )
        passenger.update(self, notification)

    def remove_passenger(self, passenger: Passenger) -> None:
        """Usuwa pasażera z przejazdu, jeśli jest jego uczestnikiem.

        Args:
            passenger: Pasażer, który ma zostać usunięty z przejazdu.

        Raises:
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym usunięcie pasażera.
            PassengerNotFoundException: Jeśli pasażer nie jest członkiem przejazdu.
        """
        self._check_operation_allowed()
        if passenger not in self.passengers:
            raise PassengerNotFoundException("Pasażer nie jest członkiem tego przejazdu.")

        self.passengers.remove(passenger)
        self.remove_observer(passenger)

        notification = Notification(
            type=NotificationType.PASSENGER_RESIGNED,
            content=f"{passenger.name} zrezygnował z udziału w przejeździe {self.id} ({self.start_location} -> {self.target_university})."
        )
        self.notify_observers(notification, excluded={passenger})

    def edit_ride(self, driver: Driver, new_data: dict[str, Any]) -> None:
        """Edytuje istniejący przejazd, aktualizując jego dane na podstawie dostarczonych nowych danych.

        Args:
            driver: Kierowca, który edytuje przejazd.
            new_data: Słownik zawierający nowe dane przejazdu do zaktualizowania.

        Raises:
            UnauthorizedDriverException: Jeśli kierowca nie jest właścicielem przejazdu.
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym modyfikację.
            InvalidSeatCountException: Jeśli nowa liczba miejsc jest mniejsza lub równa zero.
            SeatsBelowReservationCountException: Jeśli nowa liczba miejsc jest mniejsza niż liczba już złożonych rezerwacji.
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
            content=f"Kierowca {driver.name} zmienił szczegóły przejazdu {self.id} ({self.start_location} -> {self.target_university})."
        )
        self.notify_observers(notification, excluded={driver})

    def cancel_ride(self, driver: Driver) -> None:
        """Anuluje przejazd, zmieniając jego status na CANCELLED i powiadamiając wszystkich obserwatorów o anulowaniu.

        Args:
            driver: Kierowca, który anuluje przejazd.

        Raises:
            UnauthorizedDriverException: Jeśli kierowca nie jest właścicielem przejazdu.
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym anulowanie.
        """
        self._check_driver(driver)
        self._check_operation_allowed()

        self.status = RideStatus.CANCELLED

        notification = Notification(
            type=NotificationType.RIDE_CANCELLED,
            content=f"Kierowca {driver.name} anulował przejazd {self.id} ({self.start_location} -> {self.target_university})."
        )
        self.notify_observers(notification, excluded={driver})