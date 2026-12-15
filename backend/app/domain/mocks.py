"""Moduł zawierający klasy mocków dla interfejsów NotificationSender i RoutePlanner.
Klasy te są używane w testach jednostkowych oraz demo do symulowania zachowania systemu powiadomień i planowania tras przejazdów."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.domain.interfaces import NotificationSender, Observer, RoutePlanner
from app.domain.models import Notification, Ride

@dataclass
class SentNotification:
    """Reprezentuje wysłane powiadomienie w systemie. Zawiera informacje o odbiorcy powiadomienia oraz samym powiadomieniu."""
    recipient: Observer
    notification: Notification

class MockNotificationSender(NotificationSender):
    """Mockowa implementacja interfejsu NotificationSender. Zamiast wysyłać rzeczywiste powiadomienia, zapisuje je w liście sent_notifications, co pozwala na testowanie i weryfikację wysyłanych powiadomień."""
    def __init__(self) -> None:
        """Inicjalizuje instancję MockNotificationSender. Tworzy pustą listę sent_notifications, która będzie przechowywać wysłane powiadomienia."""
        self.sent_notifications: list[SentNotification] = []

    def send_notification(self, recipient: Observer, notification: Notification) -> None:
        """Symuluje wysyłanie powiadomienia do odbiorcy. Zamiast rzeczywistego wysyłania, zapisuje powiadomienie w liście sent_notifications.

        Args:
            recipient: Obiekt implementujący interfejs Observer, który ma otrzymać powiadomienie.
            notification: Obiekt powiadomienia, który ma zostać wysłany do odbiorcy.
        """
        self.sent_notifications.append(SentNotification(recipient, notification))

    def pop_new(self) -> list[SentNotification]:
        """Zwraca listę wszystkich wysłanych powiadomień i czyści listę sent_notifications.

        Returns:
            Lista obiektów SentNotification, które zostały wysłane od ostatniego wywołania metody pop_new.
        """
        batch = list(self.sent_notifications)
        self.sent_notifications.clear()
        return batch

class MockRoutePlanner(RoutePlanner):
    """Mockowa implementacja interfejsu RoutePlanner. Zamiast rzeczywistego planowania tras, zapisuje informacje o przejazdach, dla których wywołano metodę calculate_route, w liście recalculation_history."""
    def __init__(self) -> None:
        """Inicjalizuje instancję MockRoutePlanner. Tworzy pustą listę recalculation_history, która będzie przechowywać informacje o przejazdach, dla których wywołano metodę calculate_route."""
        self.recalculation_history: list[dict[str, Any]] = []

    def calculate_route(self, ride: Ride) -> dict[str, Any]:
        """Symuluje obliczanie trasy przejazdu na podstawie informacji o przejeździe. Zamiast rzeczywistego planowania trasy, zapisuje informacje o przejeździe w liście recalculation_history i zwraca przykładowe dane trasy.
        
        Args:
            ride: Obiekt przejazdu, dla którego ma zostać obliczona trasa.

        Returns:
            Słownik zawierający informacje o obliczonej trasie.
        """
        pickup_stops = [p.pickup_location for p in ride.passengers]
        result = {
            "ride_id": ride.id,
            "start": ride.start_location,
            "stops": pickup_stops,
            "destination": ride.target_university,
            "estimated_duration_min": 20 + len(pickup_stops) * 5,
            "distance_km": round(12.5 + len(pickup_stops) * 2.3, 1)
        }
        self.recalculation_history.append(result)
        return result