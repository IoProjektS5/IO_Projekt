"""Warstwa domeny aplikacji. Zawiera definicje interfejsów, modeli, usług oraz wyjątków specyficznych dla logiki biznesowej systemu przejazdów."""
from app.domain.interfaces import (
    NotificationSender,
    Observer,
    RideService,
    RoutePlanner,
    Subject
)
from app.domain.models import (
    Driver,
    Notification,
    NotificationType,
    Passenger,
    Ride,
    RideStatus,
    RouteUpdater,
    RideMatch,
    RideSearchCriteria
)
from app.domain.services import RideSystem
from app.domain.mocks import MockNotificationSender, MockRoutePlanner, SentNotification
from app.domain.exceptions import (
    DomainException,
    InvalidSeatCountException,
    SeatsBelowReservationCountException,
    UnauthorizedDriverException,
    RideNotModifiableException,
    NoSeatsAvailableException,
    DuplicateReservationException,
    ReservationNotFoundException,
    PassengerNotFoundException,
    RideNotFoundException,
    RideAlreadyExistsException,
    InvalidSearchCriteriaException
)

__all__ = [
    "Observer",
    "Subject",
    "NotificationSender",
    "RoutePlanner",
    "RideService",
    "Ride",
    "Driver",
    "Passenger",
    "RouteUpdater",
    "Notification",
    "RideStatus",
    "NotificationType",
    "RideSystem",
    "MockNotificationSender",
    "MockRoutePlanner",
    "SentNotification",
    "DomainException",
    "InvalidSeatCountException",
    "SeatsBelowReservationCountException",
    "UnauthorizedDriverException",
    "RideNotModifiableException",
    "NoSeatsAvailableException",
    "DuplicateReservationException",
    "ReservationNotFoundException",
    "PassengerNotFoundException",
    "RideNotFoundException",
    "RideAlreadyExistsException",
    "InvalidSearchCriteriaException",
    "RideMatch",
    "RideSearchCriteria"
]