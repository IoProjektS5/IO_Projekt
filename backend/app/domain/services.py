"""Implementacja serwisu zarządzania przejazdami."""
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
    """Serwis zarządzający przejazdami w systemie.

    Przechowuje listę przejazdów i deleguje operacje do odpowiednich
    metod :class:`Ride`. Umożliwia rejestrację domyślnych obserwatorów
    (np. :class:`RouteUpdater`), którzy są automatycznie dodawani do
    każdego nowo dodanego przejazdu.

    Attributes:
        rides: Lista przejazdów zarządzanych przez system.
        default_observers: Obserwatorzy dodawani automatycznie do
            każdego nowego przejazdu.

    """

    def __init__(self, default_observers: list[Observer] | None = None) -> None:
        """Tworzy nowy serwis przejazdów.

        Args:
            default_observers: Opcjonalna lista obserwatorów, którzy mają
                być automatycznie rejestrowani w każdym dodawanym
                przejeździe.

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
        """Dodaje przejazd do systemu.

        Rejestruje domyślnych obserwatorów w przejeździe.

        Args:
            ride: Przejazd do dodania.
            driver: Kierowca uprawniony do dodania (musi być właścicielem).

        Raises:
            RideAlreadyExistsException: Gdy przejazd już istnieje w systemie.
            UnauthorizedDriverException: Gdy ``driver`` nie jest kierowcą przejazdu.

        """
        if ride in self.rides:
            raise RideAlreadyExistsException("Ride already exists")
        ride._check_driver(driver)

        for observer in self.default_observers:
            ride.add_observer(observer)

        self.rides.append(ride)

    def edit_ride(self, ride: Ride, driver: Driver, new_data: dict[str, Any]) -> None:
        """Modyfikuje dane przejazdu w systemie.

        Args:
            ride: Przejazd do edycji.
            driver: Kierowca uprawniony do edycji.
            new_data: Słownik z nowymi wartościami pól.

        Raises:
            RideNotFoundException: Gdy przejazd nie istnieje w systemie.
            UnauthorizedDriverException: Gdy ``driver`` nie jest kierowcą przejazdu.
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.
            InvalidSeatCountException: Gdy nowa liczba miejsc jest niedodatnia.
            SeatsBelowReservationCountException: Gdy nowa liczba miejsc jest
                mniejsza niż liczba zajętych i oczekujących miejsc.
        """
        target = self._get_ride(ride)
        target.edit_ride(driver, new_data)

    def delete_ride(self, ride: Ride, driver: Driver) -> None:
        """Anuluje (usuwa) przejazd z systemu.

        Args:
            ride: Przejazd do anulowania.
            driver: Kierowca uprawniony do anulowania.

        Raises:
            RideNotFoundException: Gdy przejazd nie istnieje w systemie.
            UnauthorizedDriverException: Gdy ``driver`` nie jest kierowcą przejazdu.
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.

        """
        target = self._get_ride(ride)
        target.cancel_ride(driver)

    def submit_reservation(self, ride: Ride, passenger: Passenger) -> None:
        """Składa rezerwację miejsca w przejeździe.

        Args:
            ride: Przejazd, w którym składana jest rezerwacja.
            passenger: Pasażer składający rezerwację.

        Raises:
            RideNotFoundException: Gdy przejazd nie istnieje w systemie.
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.
            NoSeatsAvailableException: Gdy brak wolnych miejsc.
            DuplicateReservationException: Gdy pasażer już złożył rezerwację
                lub jest członkiem przejazdu.
        """
        target = self._get_ride(ride)
        target.submit_reservation(passenger)

    def reject_reservation(self, ride: Ride, passenger: Passenger) -> None:
        """Odrzuca rezerwację pasażera w przejeździe.

        Args:
            ride: Przejazd, którego dotyczy rezerwacja.
            passenger: Pasażer, którego rezerwacja jest odrzucana.

        Raises:
            RideNotFoundException: Gdy przejazd nie istnieje w systemie.
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.
            ReservationNotFoundException: Gdy pasażer nie ma oczekującej rezerwacji.

        """
        target = self._get_ride(ride)
        target.reject_reservation(passenger)

    def add_passenger(self, ride: Ride, passenger: Passenger) -> None:
        """Akceptuje pasażera w przejeździe.

        Args:
            ride: Przejazd, do którego dołączany jest pasażer.
            passenger: Pasażer do zaakceptowania.

        Raises:
            RideNotFoundException: Gdy przejazd nie istnieje w systemie.
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.
            NoSeatsAvailableException: Gdy brak wolnych miejsc.

        """
        target = self._get_ride(ride)
        target.add_passenger(passenger)

    def remove_passenger(self, ride: Ride, passenger: Passenger) -> None:
        """Usuwa pasażera z przejazdu.

        Args:
            ride: Przejazd, z którego usuwany jest pasażer.
            passenger: Pasażer do usunięcia.

        Raises:
            RideNotFoundException: Gdy przejazd nie istnieje w systemie.
            RideNotModifiableException: Gdy przejazd nie ma statusu ``PLANNED``.
            PassengerNotFoundException: Gdy pasażer nie jest członkiem przejazdu.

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