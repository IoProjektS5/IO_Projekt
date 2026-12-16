"""Interfejsy domenowe systemu przejazdów.

Definiują kontrakty dla obserwatorów, podmiotów,
wysyłania powiadomień, planowania tras oraz operacji na przejazdach.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from app.domain.models import Driver, Passenger, Notification, Ride, RideMatch, RideSearchCriteria


class Observer(ABC):
    """Interfejs obserwatora w wzorcu Observer.

    Obiekty implementujące ten interfejs mogą być rejestrowane w
    :class:`Subject` i otrzymują powiadomienia o zmianach stanu przejazdu.
    """

    @abstractmethod
    def update(self, ride: Ride, notification: Notification) -> None:
        """Odbiera powiadomienie o zdarzeniu dotyczącym przejazdu.

        Args:
            ride: Przejazd, którego dotyczy powiadomienie.
            notification: Obiekt powiadomienia zawierający informacje o zmianie stanu przejazdu.

        """
        pass


class Subject(ABC):
    """Interfejs podmiotu w wzorcu Observer.

    Umożliwia rejestrację, wyrejestrowanie i powiadamianie obserwatorów.
    """

    @abstractmethod
    def add_observer(self, observer: Observer) -> None:
        """Rejestruje obserwatora.

        Args:
            observer: Obserwator do dodania.

        """
        pass

    @abstractmethod
    def remove_observer(self, observer: Observer) -> None:
        """Wyrejestrowuje obserwatora.

        Args:
            observer: Obserwator do usunięcia.

        """
        pass

    @abstractmethod
    def notify_observers(
        self,
        notification: Notification,
        excluded: set[Observer] | None = None,
    ) -> None:
        """Powiadamia wszystkich obserwatorów poza wykluczonymi.

        Args:
            notification: Powiadomienie do rozesłania.
            excluded: Zbiór obserwatorów, którzy nie powinni otrzymać
                powiadomienia (np. nadawca lub podmiot już powiadomiony).

        """
        pass


class NotificationSender(ABC):
    """Interfejs wysyłacza powiadomień. Implementacje tego interfejsu są odpowiedzialne za wysyłanie powiadomień do odbiorców."""
    @abstractmethod
    def send_notification(
        self,
        recipient: Observer,
        notification: Notification,
    ) -> None:
        """Wysyła powiadomienie do wskazanego odbiorcy.

        Args:
            recipient: Odbiorca powiadomienia.
            notification: Powiadomienie do wysłania.

        """
        pass



class RoutePlanner(ABC):
    """Interfejs planisty tras. Implementacje tego interfejsu są odpowiedzialne za obliczanie tras przejazdów."""
    @abstractmethod
    def calculate_route(self, ride: Ride) -> dict[str, Any]:
        """Oblicza trasę dla podanego przejazdu.

        Args:
            ride: Przejazd, dla którego należy obliczyć trasę.

        Returns:
            Słownik opisujący trasę (np. identyfikator przejazdu, lista
            przystanków, czas przejazdu, dystans).

        """
        pass



class RideService(ABC):
    """Interfejs serwisu przejazdów. Implementacje tego interfejsu są odpowiedzialne za zarządzanie przejazdami, rezerwacjami i wyszukiwaniem przejazdów."""
    @abstractmethod
    def add_ride(self, ride: Ride, driver: Driver) -> None:
        """Dodaje przejazd do systemu.

        Args:
            ride: Przejazd do dodania.
            driver: Kierowca uprawniony do dodania przejazdu.

        """
        pass

    @abstractmethod
    def edit_ride(self, ride: Ride, driver: Driver, new_data: dict[str, Any]) -> None:
        """Modyfikuje dane istniejącego przejazdu.

        Args:
            ride: Przejazd do edycji.
            driver: Kierowca uprawniony do edycji.
            new_data: Słownik z nowymi wartościami pól przejazdu.

        """
        pass

    @abstractmethod
    def delete_ride(self, ride: Ride, driver: Driver) -> None:
        """Anuluje (usuwa) przejazd z systemu.

        Args:
            ride: Przejazd do anulowania.
            driver: Kierowca uprawniony do anulowania.

        """
        pass

    @abstractmethod
    def add_passenger(self, ride: Ride, passenger: Passenger) -> None:
        """Akceptuje pasażera w przejeździe.

        Args:
            ride: Przejazd, do którego dołączany jest pasażer.
            passenger: Pasażer do zaakceptowania.

        """
        pass

    @abstractmethod
    def remove_passenger(self, ride: Ride, passenger: Passenger) -> None:
        """Usuwa pasażera z przejazdu.

        Args:
            ride: Przejazd, z którego usuwany jest pasażer.
            passenger: Pasażer do usunięcia.

        """
        pass

    @abstractmethod
    def submit_reservation(self, ride: Ride, passenger: Passenger) -> None:
        """Składa rezerwację miejsca w przejeździe.

        Args:
            ride: Przejazd, w którym składana jest rezerwacja.
            passenger: Pasażer składający rezerwację.

        """
        pass

    @abstractmethod
    def reject_reservation(self, ride: Ride, passenger: Passenger) -> None:
        """Odrzuca rezerwację pasażera w przejeździe.

        Args:
            ride: Przejazd, którego dotyczy rezerwacja.
            passenger: Pasażer, którego rezerwacja jest odrzucana.

        """
        pass

    @abstractmethod
    def search_rides(self, criteria: RideSearchCriteria) -> list[RideMatch]:
        """Wyszukuje przejazdy w systemie na podstawie określonych kryteriów wyszukiwania.

        Args:
            criteria: Obiekt zawierający kryteria wyszukiwania przejazdów.

        Returns:
            Lista obiektów RideMatch, które spełniają kryteria wyszukiwania.
        """
        pass