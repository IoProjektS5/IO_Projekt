from __future__ import annotations

from typing import Any

from app.domain.interfaces import Observer, RideService
from app.domain.models import Driver, Passenger, Ride, RideSearchCriteria, RideMatch, RideStatus
from app.domain.exceptions import (
    RideAlreadyExistsException,
    RideNotFoundException,
    InvalidSearchCriteriaException
)

class RideSystem(RideService):
    def __init__(self, default_observers: list[Observer] | None = None) -> None:
        self.rides: list[Ride] = []
        self.default_observers = default_observers or []

    @staticmethod
    def _validate_search_criteria(criteria: RideSearchCriteria) -> None:
        if not criteria.pickup_location.strip() or not criteria.target_university.strip():
            raise InvalidSearchCriteriaException("Pickup location and target university must be provided")

    @staticmethod
    def _matches_search_criteria(ride: Ride, criteria: RideSearchCriteria) -> bool:
        target = criteria.target_university.strip().lower()
        return (
            ride.status == RideStatus.PLANNED
            and ride.available_seats > 0
            and ride.target_university.strip().lower() == target
        )

    def _get_ride(self, ride: Ride) -> Ride:
        if ride not in self.rides:
            raise RideNotFoundException("Ride not found")
        return ride

    def add_ride(self, ride: Ride, driver: Driver) -> None:
        if ride in self.rides:
            raise RideAlreadyExistsException("Ride already exists")
        ride._check_driver(driver)

        for observer in self.default_observers:
            ride.add_observer(observer)

        self.rides.append(ride)

    def edit_ride(self, ride: Ride, driver: Driver, new_data: dict[str, Any]) -> None:
        target = self._get_ride(ride)
        target.edit_ride(driver, new_data)

    def delete_ride(self, ride: Ride, driver: Driver) -> None:
        target = self._get_ride(ride)
        target.cancel_ride(driver)

    def submit_reservation(self, ride: Ride, passenger: Passenger) -> None:
        target = self._get_ride(ride)
        target.submit_reservation(passenger)

    def reject_reservation(self, ride: Ride, passenger: Passenger) -> None:
        target = self._get_ride(ride)
        target.reject_reservation(passenger)

    def add_passenger(self, ride: Ride, passenger: Passenger) -> None:
        target = self._get_ride(ride)
        target.add_passenger(passenger)

    def remove_passenger(self, ride: Ride, passenger: Passenger) -> None:
        target = self._get_ride(ride)
        target.remove_passenger(passenger)

    def search_rides(self, criteria: RideSearchCriteria) -> list[RideMatch]:
        self._validate_search_criteria(criteria)

        matching_rides = [
            ride
            for ride in self.rides
            if self._matches_search_criteria(ride, criteria)
        ]
        matching_rides.sort(key=lambda ride: ride.arrival_time)
        return [RideMatch(ride=ride) for ride in matching_rides]