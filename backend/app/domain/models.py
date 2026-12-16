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
    PLANNED = "planned"
    CANCELLED = "cancelled"
    FINISHED = "finished"

class NotificationType(Enum):
    NEW_RESERVATION = "new_reservation"
    RESERVATION_ACCEPTED = "reservation_accepted"
    RESERVATION_REJECTED = "reservation_rejected"
    PASSENGER_RESIGNED = "passenger_resigned"
    RIDE_EDITED = "ride_edited"
    RIDE_CANCELLED = "ride_cancelled"


@dataclass(frozen=True)
class Notification:
    type: NotificationType
    content: str
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass(frozen=True)
class RideSearchCriteria:
    pickup_location: str
    target_university: str

@dataclass(frozen=True)
class RideMatch:
    ride: Ride

@dataclass
class Driver(Observer):
    id: int
    name: str
    email: str
    pickup_location: str
    notification_sender: NotificationSender

    def update(self, ride: Ride, notification: Notification) -> None:
        self.notification_sender.send_notification(self, notification)

    def __hash__(self) -> int:
        return hash(("Driver", self.id))

    def __eq__(self, other: Any) -> bool:
        return isinstance(other, Driver) and self.id == other.id

@dataclass
class Passenger(Observer):
    id: int
    name: str
    email: str
    pickup_location: str
    notification_sender: NotificationSender

    def update(self, ride: Ride, notification: Notification) -> None:
        self.notification_sender.send_notification(self, notification)

    def __hash__(self) -> int:
        return hash(("Passenger", self.id))

    def __eq__(self, other: Any) -> bool:
        return isinstance(other, Passenger) and self.id == other.id

class RouteUpdater(Observer):
    TYPES_REQUIRING_RECALCULATION = {
        NotificationType.RESERVATION_ACCEPTED,
        NotificationType.PASSENGER_RESIGNED,
        NotificationType.RIDE_EDITED,
    }

    def __init__(self, route_planner: RoutePlanner) -> None:
        self.route_planner = route_planner

    def update(self, ride: Ride, notification: Notification) -> None:
        if notification.type in self.TYPES_REQUIRING_RECALCULATION:
            result = self.route_planner.calculate_route(ride)
            ride.route_schedule = result

class Ride(Subject):
    def __init__(
            self,
            id: int,
            start_location: str,
            target_university: str,
            arrival_time: datetime,
            no_of_seats: int,
            driver: Driver
    ) -> None:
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
        return len(self.passengers) + len(self.pending_passengers)

    @property
    def available_seats(self) -> int:
        return self.no_of_seats - self.reserved_seats

    def add_observer(self, observer: Observer) -> None:
        if observer not in self.observers:
            self.observers.append(observer)

    def remove_observer(self, observer: Observer) -> None:
        if observer in self.observers:
            self.observers.remove(observer)

    def notify_observers(self, notification: Notification, excluded: set[Observer] | None = None) -> None:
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
        self._check_driver(driver)
        self._check_operation_allowed()

        self.status = RideStatus.CANCELLED

        notification = Notification(
            type=NotificationType.RIDE_CANCELLED,
            content=f"Kierowca {driver.name} anulował przejazd {self.id} ({self.start_location} -> {self.target_university})."
        )
        self.notify_observers(notification, excluded={driver})