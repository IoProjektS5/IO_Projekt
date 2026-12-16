"""Moduł zawierający klasy mocków dla interfejsów NotificationSender i RoutePlanner.
Klasy te są używane w testach jednostkowych oraz demo do symulowania zachowania systemu powiadomień i planowania tras przejazdów."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.domain.interfaces import NotificationSender, Observer, RoutePlanner
from app.domain.models import Notification, Ride


@dataclass
class SentNotification:
    """Rekord wysłanego powiadomienia w mocku.

    Attributes:
        recipient: Odbiorca powiadomienia.
        notification: Wysłane powiadomienie.

    """

    recipient: Observer
    notification: Notification


class MockNotificationSender(NotificationSender):
    """Mock :class:`NotificationSender` zapisujący wysłane powiadomienia.

    Zamiast rzeczywistej wysyłki przechowuje powiadomienia w liście
    ``sent_notifications``, co pozwala testom weryfikować, kto i co
    otrzymał.

    Attributes:
        sent_notifications: Lista wszystkich wysłanych powiadomień.

    """

    def __init__(self) -> None:
        """Inicjalizuje instancję MockNotificationSender. Tworzy pustą listę sent_notifications, która będzie przechowywać wysłane powiadomienia."""
        self.sent_notifications: list[SentNotification] = []

    def send_notification(
        self,
        recipient: Observer,
        notification: Notification,
    ) -> None:
        """Zapisuje powiadomienie w liście wysłanych.

        Args:
            recipient: Odbiorca powiadomienia.
            notification: Powiadomienie do zapisania.

        """
        self.sent_notifications.append(SentNotification(recipient, notification))

    def pop_new(self) -> list[SentNotification]:
        """Zwraca wszystkie zapisane powiadomienia i czyści listę.

        Returns:
            Lista powiadomień wysłanych od ostatniego wywołania
            :meth:`pop_new`.

        """
        batch = list(self.sent_notifications)
        self.sent_notifications.clear()
        return batch


class MockRoutePlanner(RoutePlanner):
    """Mock :class:`RoutePlanner` generujący deterministyczną trasę.

    Zwraca trasę w formacie słownika i zapisuje każde wywołanie
    w historii ``recalculation_history``.

    Attributes:
        recalculation_history: Lista słowników zwróconych przez kolejne
            wywołania :meth:`calculate_route`.

    """

    def __init__(self) -> None:
        """Inicjalizuje pustą listę wysłanych powiadomień."""
        self.recalculation_history: list[dict[str, Any]] = []

    def calculate_route(self, ride: Ride) -> dict[str, Any]:
        """Oblicza trasę na podstawie aktualnych pasażerów przejazdu.

        Args:
            ride: Przejazd, dla którego obliczana jest trasa.

        Returns:
            Słownik z kluczami: ``ride_id``, ``start``, ``stops``,
            ``destination``, ``estimated_duration_min``, ``distance_km``.

        """
        pickup_stops = [p.pickup_location for p in ride.passengers]
        result = {
            "ride_id": ride.id,
            "start": ride.start_location,
            "stops": pickup_stops,
            "destination": ride.target_university,
            "estimated_duration_min": 20 + len(pickup_stops) * 5,
            "distance_km": round(12.5 + len(pickup_stops) * 2.3, 1),
        }
        self.recalculation_history.append(result)
        return result