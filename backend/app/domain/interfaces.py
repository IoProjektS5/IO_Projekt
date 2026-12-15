from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from app.domain.models import Driver, Passenger, Notification, Ride, RideMatch, RideSearchCriteria

class Observer(ABC):
    @abstractmethod
    def update(self, ride: Ride, notification: Notification) -> None:
        pass

class Subject(ABC):
    @abstractmethod
    def add_observer(self, observer: Observer) -> None:
        pass

    @abstractmethod
    def remove_observer(self, observer: Observer) -> None:
        pass

    @abstractmethod
    def notify_observers(self, notification: Notification, excluded: set[Observer] | None = None) -> None:
        pass

class NotificationSender(ABC):
    @abstractmethod
    def send_notification(self, recipient: Observer, notification: Notification) -> None:
        pass

class RoutePlanner(ABC):
    @abstractmethod
    def calculate_route(self, ride: Ride) -> dict[str, Any]:
        pass

class RideService(ABC):
    @abstractmethod
    def add_ride(self, ride: Ride, driver: Driver) -> None:
        pass

    @abstractmethod
    def edit_ride(self, ride: Ride, driver: Driver, new_data: dict[str, Any]) -> None:
        pass

    @abstractmethod
    def delete_ride(self, ride: Ride, driver: Driver) -> None:
        pass

    @abstractmethod
    def add_passenger(self, ride: Ride, passenger: Passenger) -> None:
        pass

    @abstractmethod
    def remove_passenger(self, ride: Ride, passenger: Passenger) -> None:
        pass

    @abstractmethod
    def submit_reservation(self, ride: Ride, passenger: Passenger) -> None:
        pass

    @abstractmethod
    def reject_reservation(self, ride: Ride, passenger: Passenger) -> None:
        pass

    @abstractmethod
    def search_rides(self, criteria: RideSearchCriteria) -> list[RideMatch]:
        pass