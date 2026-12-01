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
            departure_time: datetime,
            no_of_seats: int,
            driver: Driver
    ) -> None:
        if no_of_seats <= 0:
            raise ValueError("Number of seats must be greater than zero.")

        self.id = id
        self.start_location = start_location
        self.target_university = target_university
        self.departure_time = departure_time
        self.no_of_seats = no_of_seats
        self.status = RideStatus.PLANNED
        self.driver = driver
        self.route_schedule: dict[str, Any] = {}

        self.observers: list[Observer] = []
        self.passengers: list[Passenger] = []
        self.pending_passengers: list[Passenger] = []

        if driver is not None:
            self.add_observer(driver)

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
            raise PermissionError("Only the assigned driver can perform this action.")

    def _check_operation_allowed(self) -> None:
        if self.status != RideStatus.PLANNED:
            raise ValueError(f"Operation not allowed if the ride is in {self.status.value} status.")

    def submit_reservation(self, passenger: Passenger) -> None:
        self._check_operation_allowed()
        if len(self.passengers) >= self.no_of_seats:
            raise ValueError("No available seats left for this ride.")
        if passenger in self.pending_passengers or passenger in self.passengers:
            raise ValueError("Passenger has already submitted a reservation or is already a member.")

        self.pending_passengers.append(passenger)
        if self.driver is not None:
            notification = Notification(
                type=NotificationType.NEW_RESERVATION,
                content=f"New reservation request from {passenger.name} (pickup location: {passenger.pickup_location})."
            )
            self.driver.update(self, notification)

    def add_passenger(self, passenger: Passenger) -> None:
        self._check_operation_allowed()
        if len(self.passengers) >= self.no_of_seats:
            raise ValueError("No available seats left for this ride.")
        if passenger not in self.passengers:
            self.passengers.append(passenger)
            self.add_observer(passenger)
            if passenger in self.pending_passengers:
                self.pending_passengers.remove(passenger)

            notification = Notification(
                type=NotificationType.RESERVATION_ACCEPTED,
                content=f"Your reservation request for ride {self.id} ({self.start_location} -> {self.target_university}) has been accepted."
            )
            passenger.update(self, notification)
            self.notify_observers(notification, excluded={self.driver, *self.passengers})

    def reject_reservation(self, passenger: Passenger) -> None:
        self._check_operation_allowed()
        if passenger not in self.pending_passengers:
            raise ValueError("No pending reservation to reject from this passenger.")

        self.pending_passengers.remove(passenger)
        notification = Notification(
            type=NotificationType.RESERVATION_REJECTED,
            content=f"Your reservation request for ride {self.id} ({self.start_location} -> {self.target_university}) has been rejected."
        )
        passenger.update(self, notification)

    def remove_passenger(self, passenger: Passenger) -> None:
        self._check_operation_allowed()
        if passenger not in self.passengers:
            raise ValueError("Passenger is not part of this ride.")

        self.passengers.remove(passenger)
        self.remove_observer(passenger)

        notification = Notification(
            type=NotificationType.PASSENGER_RESIGNED,
            content=f"{passenger.name} has resigned from ride {self.id} ({self.start_location} -> {self.target_university})."
        )
        self.notify_observers(notification, excluded={passenger})

    def edit_ride(self, driver: Driver, new_data: dict[str, Any]) -> None:
        self._check_driver(driver)
        self._check_operation_allowed()

        if "start_location" in new_data:
            self.start_location = new_data["start_location"]
        if "target_university" in new_data:
            self.target_university = new_data["target_university"]
        if "departure_time" in new_data:
            self.departure_time = new_data["departure_time"]
        if "no_of_seats" in new_data:
            new_no_of_seats = new_data["no_of_seats"]
            if new_no_of_seats < len(self.passengers):
                raise ValueError("Cannot reduce the number of seats below the current number of passengers.")
            self.no_of_seats = new_no_of_seats

        notification = Notification(
            type=NotificationType.RIDE_EDITED,
            content=f"Driver {driver.name} has edited ride details ({self.start_location} -> {self.target_university})."
        )
        self.notify_observers(notification, excluded={driver})

    def cancel_ride(self, driver: Driver) -> None:
        self._check_driver(driver)
        self._check_operation_allowed()

        self.status = RideStatus.CANCELLED

        notification = Notification(
            type=NotificationType.RIDE_CANCELLED,
            content=f"Driver {driver.name} has cancelled ride {self.id} ({self.start_location} -> {self.target_university})."
        )
        self.notify_observers(notification, excluded={driver})