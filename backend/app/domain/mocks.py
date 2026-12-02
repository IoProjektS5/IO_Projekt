from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.domain.interfaces import NotificationSender, Observer, RoutePlanner
from app.domain.models import Notification, Ride

@dataclass
class SentNotification:
    recipient: Observer
    notification: Notification

class MockNotificationSender(NotificationSender):
    def __init__(self) -> None:
        self.sent_notifications: list[SentNotification] = []

    def send_notification(self, recipient: Observer, notification: Notification) -> None:
        self.sent_notifications.append(SentNotification(recipient, notification))

    def pop_new(self) -> list[SentNotification]:
        batch = list(self.sent_notifications)
        self.sent_notifications.clear()
        return batch

class MockRoutePlanner(RoutePlanner):
    def __init__(self) -> None:
        self.recalculation_history: list[dict[str, Any]] = []

    def calculate_route(self, ride: Ride) -> dict[str, Any]:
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