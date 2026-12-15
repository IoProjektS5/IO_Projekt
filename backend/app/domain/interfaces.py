"""Interfejsy dla systemu powiadomień i zarządzania przejazdami w aplikacji. Zawiera definicje abstrakcyjnych klas bazowych (ABC) dla obserwatorów, obiektów obserwowanych, wysyłaczy powiadomień, planistów tras oraz serwisów przejazdów."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from app.domain.models import Driver, Passenger, Notification, Ride, RideMatch, RideSearchCriteria

class Observer(ABC):
    """Interfejs obserwatora w systemie powiadomień. Obserwatorzy są powiadamiani o zmianach w stanie obiektu, który obserwują."""
    @abstractmethod
    def update(self, ride: Ride, notification: Notification) -> None:
        """Metoda wywoływana, gdy obserwowany obiekt zmienia swój stan. Obserwator otrzymuje informacje o przejeździe i powiadomieniu.
        
        Args:
            ride: Obiekt przejazdu, którego stan uległ zmianie.
            notification: Obiekt powiadomienia zawierający informacje o zmianie stanu przejazdu.
        """
        pass

class Subject(ABC):
    """Interfejs obiektu obserwowanego w systemie powiadomień. Obiekt obserwowany może mieć wielu obserwatorów, którzy są powiadamiani o zmianach w jego stanie."""
    @abstractmethod
    def add_observer(self, observer: Observer) -> None:
        """Dodaje obserwatora do listy obserwatorów obiektu. Obserwator będzie powiadamiany o zmianach w stanie obiektu.
        
        Args:
            observer: Obiekt implementujący interfejs Observer, który ma zostać dodany do listy obserwatorów.
        """
        pass

    @abstractmethod
    def remove_observer(self, observer: Observer) -> None:
        """Usuwa obserwatora z listy obserwatorów obiektu.
        
        Args:
            observer: Obiekt implementujący interfejs Observer, który ma zostać usunięty z listy obserwatorów.
        """
        pass

    @abstractmethod
    def notify_observers(self, notification: Notification, excluded: set[Observer] | None = None) -> None:
        """Powiadamia wszystkich obserwatorów o zmianach w stanie obiektu, z wyjątkiem tych, którzy zostali wykluczeni.

        Args:
            notification: Obiekt powiadomienia, który ma zostać przekazany obserwatorom.
            excluded: Zbiór obserwatorów, którzy mają zostać wykluczeni z powiadomień. Domyślnie None.
        """
        pass

class NotificationSender(ABC):
    """Interfejs wysyłacza powiadomień. Implementacje tego interfejsu są odpowiedzialne za wysyłanie powiadomień do odbiorców."""
    @abstractmethod
    def send_notification(self, recipient: Observer, notification: Notification) -> None:
        """Wysyła powiadomienie do określonego odbiorcy.

        Args:
            recipient: Obiekt implementujący interfejs Observer, który ma otrzymać powiadomienie.
            notification: Obiekt powiadomienia, który ma zostać wysłany do odbiorcy.
        """
        pass

class RoutePlanner(ABC):
    """Interfejs planisty tras. Implementacje tego interfejsu są odpowiedzialne za obliczanie tras przejazdów."""
    @abstractmethod
    def calculate_route(self, ride: Ride) -> dict[str, Any]:
        """Oblicza trasę przejazdu na podstawie informacji o przejeździe.

        Args:
            ride: Obiekt przejazdu, dla którego ma zostać obliczona trasa.

        Returns:
            Słownik zawierający informacje o obliczonej trasie, takie jak czas przejazdu, odległość itp.
        """
        pass

class RideService(ABC):
    """Interfejs serwisu przejazdów. Implementacje tego interfejsu są odpowiedzialne za zarządzanie przejazdami, rezerwacjami i wyszukiwaniem przejazdów."""
    @abstractmethod
    def add_ride(self, ride: Ride, driver: Driver) -> None:
        """Dodaje nowy przejazd do systemu.

        Args:
            ride: Obiekt przejazdu, który ma zostać dodany.
            driver: Kierowca, który dodaje przejazd.
        """
        pass

    @abstractmethod
    def edit_ride(self, ride: Ride, driver: Driver, new_data: dict[str, Any]) -> None:
        """Edytuje istniejący przejazd w systemie.

        Args:
            ride: Obiekt przejazdu, który ma zostać edytowany.
            driver: Kierowca, który edytuje przejazd.
            new_data: Słownik zawierający nowe dane przejazdu do zaktualizowania.
        """
        pass

    @abstractmethod
    def delete_ride(self, ride: Ride, driver: Driver) -> None:
        """Usuwa istniejący przejazd z systemu.

        Args:
            ride: Obiekt przejazdu, który ma zostać usunięty.
            driver: Kierowca, który usuwa przejazd.
        """
        pass

    @abstractmethod
    def add_passenger(self, ride: Ride, passenger: Passenger) -> None:
        """Dodaje pasażera do przejazdu.

        Args:
            ride: Obiekt przejazdu, do którego ma zostać dodany pasażer.
            passenger: Pasażer, który ma zostać dodany do przejazdu.
        """
        pass

    @abstractmethod
    def remove_passenger(self, ride: Ride, passenger: Passenger) -> None:
        """Usuwa pasażera z przejazdu.

        Args:
            ride: Obiekt przejazdu, z którego ma zostać usunięty pasażer.
            passenger: Pasażer, który ma zostać usunięty z przejazdu.
        """
        pass

    @abstractmethod
    def submit_reservation(self, ride: Ride, passenger: Passenger) -> None:
        """Składa rezerwację na dołączenie do przejazdu dla pasażera.

        Args:
            ride: Obiekt przejazdu, na który ma zostać złożona rezerwacja.
            passenger: Pasażer, który składa rezerwację na przejazd.
        """
        pass

    @abstractmethod
    def reject_reservation(self, ride: Ride, passenger: Passenger) -> None:
        """Odrzuca rezerwację pasażera na przejazd.

        Args:
            ride: Obiekt przejazdu, dla którego ma zostać odrzucona rezerwacja.
            passenger: Pasażer, którego rezerwacja ma zostać odrzucona.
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