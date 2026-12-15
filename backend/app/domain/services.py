"""Serwis zarządzania przejazdami w aplikacji. Zawiera implementację logiki biznesowej dla operacji związanych z przejazdami, takich jak dodawanie, edytowanie, usuwanie przejazdów, składanie i odrzucanie rezerwacji pasażerów oraz wyszukiwanie przejazdów na podstawie określonych kryteriów."""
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
    """Serwis zarządzania przejazdami w aplikacji. Implementuje logikę biznesową dla operacji związanych z przejazdami."""
    def __init__(self, default_observers: list[Observer] | None = None) -> None:
        """Inicjalizuje instancję serwisu RideSystem.
        
        Args:
            default_observers: Lista domyślnych obserwatorów, którzy będą powiadamiani o zmianach w przejazdach. Jeśli nie zostanie podana, lista obserwatorów będzie pusta.
        """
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
        """Dodaje nowy przejazd do systemu.
        
        Args:
            ride: Obiekt przejazdu, który ma zostać dodany.
            driver: Kierowca, który będzie kierował przejazdem.
        
        Raises:
            RideAlreadyExistsException: Jeśli przejazd już istnieje w systemie.
            UnauthorizedDriverException: Jeśli kierowca nie jest uprawniony do dodania przejazdu.
        """
        if ride in self.rides:
            raise RideAlreadyExistsException("Ride already exists")
        ride._check_driver(driver)

        for observer in self.default_observers:
            ride.add_observer(observer)

        self.rides.append(ride)

    def edit_ride(self, ride: Ride, driver: Driver, new_data: dict[str, Any]) -> None:
        """Edytuje istniejący przejazd w systemie.
        
        Args:
            ride: Obiekt przejazdu, który ma zostać edytowany.
            driver: Kierowca, który ma edytować przejazd.
            new_data: Słownik z nowymi danymi przejazdu.

        Raises:
            InvalidSeatCountException: Jeśli podana liczba miejsc w pojeździe jest nieprawidłowa (np. mniejsza niż 1).
            RideNotFoundException: Jeśli przejazd nie został znaleziony.
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym edycję.
            SeatsBelowReservationCountException: Jeśli liczba miejsc w pojeździe jest mniejsza niż liczba już złożonych rezerwacji.
            UnauthorizedDriverException: Jeśli kierowca nie jest uprawniony do edycji przejazdu.
        """
        target = self._get_ride(ride)
        target.edit_ride(driver, new_data)

    def delete_ride(self, ride: Ride, driver: Driver) -> None:
        """Anuluje istniejący przejazd w systemie poprzez zmianę jego statusu na "CANCELLED".

        Args:
            ride: Obiekt przejazdu, który ma zostać usunięty.
            driver: Kierowca, który ma usunąć przejazd.

        Raises:
            RideNotFoundException: Jeśli przejazd nie został znaleziony.
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym usunięcie.
            UnauthorizedDriverException: Jeśli kierowca nie jest uprawniony do usunięcia przejazdu.
        """
        target = self._get_ride(ride)
        target.cancel_ride(driver)

    def submit_reservation(self, ride: Ride, passenger: Passenger) -> None:
        """Składa rezerwację na dołączenie do przejazdu dla pasażera.

        Args:
            ride: Obiekt przejazdu, na który ma zostać złożona rezerwacja.
            passenger: Pasażer, który składa rezerwację na przejazd.

        Raises:
            RideNotFoundException: Jeśli przejazd nie został znaleziony.
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym składanie rezerwacji.
            NoSeatsAvailableException: Jeśli nie ma dostępnych miejsc w przejeździe.
            DuplicateReservationException: Jeśli pasażer już złożył rezerwację na ten przejazd.
        """
        target = self._get_ride(ride)
        target.submit_reservation(passenger)

    def reject_reservation(self, ride: Ride, passenger: Passenger) -> None:
        """Odrzuca rezerwację pasażera na przejazd.

        Args:
            ride: Obiekt przejazdu, dla którego ma zostać odrzucona rezerwacja.
            passenger: Pasażer, którego rezerwacja ma zostać odrzucona.

        Raises:
            RideNotFoundException: Jeśli przejazd nie został znaleziony.
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym odrzucenie rezerwacji.
            ReservationNotFoundException: Jeśli rezerwacja pasażera nie została znaleziona.
        """
        target = self._get_ride(ride)
        target.reject_reservation(passenger)

    def add_passenger(self, ride: Ride, passenger: Passenger) -> None:
        """Dodaje pasażera do przejazdu.

        Args:
            ride: Obiekt przejazdu, do którego ma zostać dodany pasażer.
            passenger: Pasażer, który ma zostać dodany do przejazdu.

        Raises:
            RideNotFoundException: Jeśli przejazd nie został znaleziony.
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym dodanie pasażera.
            NoSeatsAvailableException: Jeśli nie ma dostępnych miejsc w przejeździe.
        """
        target = self._get_ride(ride)
        target.add_passenger(passenger)

    def remove_passenger(self, ride: Ride, passenger: Passenger) -> None:
        """Usuwa pasażera z przejazdu.

        Args:
            ride: Obiekt przejazdu, z którego ma zostać usunięty pasażer.
            passenger: Pasażer, który ma zostać usunięty z przejazdu.

        Raises:
            RideNotFoundException: Jeśli przejazd nie został znaleziony.
            RideNotModifiableException: Jeśli przejazd nie jest w stanie umożliwiającym usunięcie pasażera.
            PassengerNotFoundException: Jeśli pasażer nie został znaleziony w przejeździe.
        """
        target = self._get_ride(ride)
        target.remove_passenger(passenger)

    def search_rides(self, criteria: RideSearchCriteria) -> list[RideMatch]:
        """Wyszukuje przejazdy w systemie na podstawie określonych kryteriów wyszukiwania.

        Args:
            criteria: Obiekt zawierający kryteria wyszukiwania przejazdów.

        Returns:
            Lista obiektów RideMatch, które spełniają kryteria wyszukiwania.

        Raises:
            InvalidSearchCriteriaException: Jeśli kryteria wyszukiwania są nieprawidłowe (np. brak lokalizacji odbioru lub uniwersytetu docelowego).
        """
        self._validate_search_criteria(criteria)

        matching_rides = [
            ride
            for ride in self.rides
            if self._matches_search_criteria(ride, criteria)
        ]
        matching_rides.sort(key=lambda ride: ride.arrival_time)
        return [RideMatch(ride=ride) for ride in matching_rides]