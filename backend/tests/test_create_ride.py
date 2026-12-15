from datetime import datetime
import pytest

from app.domain import (
    Driver,
    MockNotificationSender,
    MockRoutePlanner,
    Passenger,
    Ride,
    RideSystem,
    RouteUpdater,
)
from app.domain.models import NotificationType, RideStatus


@pytest.fixture
def notification_mock() -> MockNotificationSender:
    return MockNotificationSender()


@pytest.fixture
def route_planner_mock() -> MockRoutePlanner:
    return MockRoutePlanner()


@pytest.fixture
def route_updater(route_planner_mock: MockRoutePlanner) -> RouteUpdater:
    return RouteUpdater(route_planner=route_planner_mock)


@pytest.fixture
def ride_system(route_updater: RouteUpdater) -> RideSystem:
    return RideSystem(default_observers=[route_updater])


@pytest.fixture
def driver(notification_mock: MockNotificationSender) -> Driver:
    return Driver(
        id=1,
        name="Jan Kowalski",
        email="jan.kowalski@example.com",
        pickup_location="Przykładowa 1, Bielsko-Biała",
        notification_sender=notification_mock,
    )


@pytest.fixture
def passenger(notification_mock: MockNotificationSender) -> Passenger:
    return Passenger(
        id=2,
        name="Anna Nowak",
        email="anna.nowak@example.com",
        pickup_location="Testowa 2, Bielsko-Biała",
        notification_sender=notification_mock,
    )


@pytest.fixture
def valid_ride(driver: Driver) -> Ride:
    return Ride(
        id=101,
        start_location=driver.pickup_location,
        target_university="Uniwersytet Bielsko-Bialski",
        arrival_time=datetime(2026, 12, 10, 7, 30),
        no_of_seats=3,
        driver=driver,
    )


def test_create_ride_offer_success(
    ride_system: RideSystem,
    valid_ride: Ride,
    driver: Driver,
    route_updater: RouteUpdater,
) -> None:

    ride_system.add_ride(valid_ride, driver)

    assert valid_ride in ride_system.rides
    assert len(ride_system.rides) == 1
    assert valid_ride.status == RideStatus.PLANNED
    assert valid_ride.driver == driver
    assert driver in valid_ride.observers
    assert route_updater in valid_ride.observers
    assert valid_ride.passengers == []
    assert valid_ride.pending_passengers == []


@pytest.mark.xfail(
    reason="RideSystem.add_ride nie wywołuje RoutePlanner.calculate_route przy rejestracji oferty.",
    strict=False,
)
def test_verify_created_ride_and_calculate_route(
    ride_system: RideSystem,
    valid_ride: Ride,
    driver: Driver,
    route_planner_mock: MockRoutePlanner,
) -> None:
    expected_start = valid_ride.start_location
    expected_dest = valid_ride.target_university

    ride_system.add_ride(valid_ride, driver)

    assert len(route_planner_mock.recalculation_history) == 1
    calculated_route = route_planner_mock.recalculation_history[0]
    assert calculated_route["ride_id"] == valid_ride.id
    assert calculated_route["start"] == expected_start
    assert calculated_route["destination"] == expected_dest
    assert valid_ride.route_schedule == calculated_route


def test_passangers_joining_to_created_ride_and_update_route(
    ride_system: RideSystem,
    valid_ride: Ride,
    driver: Driver,
    passenger: Passenger,
    notification_mock: MockNotificationSender,
    route_planner_mock: MockRoutePlanner,
) -> None:

    ride_system.add_ride(valid_ride, driver)
    notification_mock.pop_new()
    route_planner_mock.recalculation_history.clear()

    ride_system.submit_reservation(valid_ride, passenger)
    ride_system.add_passenger(valid_ride, passenger)

    assert passenger in valid_ride.passengers
    assert passenger not in valid_ride.pending_passengers
    assert passenger in valid_ride.observers
    assert len(route_planner_mock.recalculation_history) == 1
    assert passenger.pickup_location in route_planner_mock.recalculation_history[0]["stops"]

    sent_types = [entry.notification.type for entry in notification_mock.pop_new()]
    assert NotificationType.NEW_RESERVATION in sent_types
    assert NotificationType.RESERVATION_ACCEPTED in sent_types


@pytest.mark.xfail(
    reason="Ride.__init__ nie waliduje pustych ani niepoprawnych nazw lokalizacji.",
    strict=False,
)
@pytest.mark.parametrize(
    "invalid_start, invalid_target",
    [
        ("", "Uniwersytet Bielsko-Bialski"),
        ("   ", "Uniwersytet Bielsko-Bialski"),
        ("Przykładowa 1, Bielsko-Biała", ""),
        ("Przykładowa 1, Bielsko-Biała", "   "),
        ("Nieistniejąca Ulica 999, Test", "Uniwersytet Bielsko-Bialski"),
    ],
)
def test_invalid_location_error_and_retry(
    ride_system: RideSystem,
    driver: Driver,
    invalid_start: str,
    invalid_target: str,
) -> None:

    with pytest.raises(ValueError):
        invalid_ride = Ride(
            id=102,
            start_location=invalid_start,
            target_university=invalid_target,
            arrival_time=datetime(2026, 12, 10, 7, 30),
            no_of_seats=3,
            driver=driver,
        )
        ride_system.add_ride(invalid_ride, driver)

    assert len(ride_system.rides) == 0

    corrected_ride = Ride(
        id=102,
        start_location="Przykładowa 1, Bielsko-Biała",
        target_university="Uniwersytet Bielsko-Bialski",
        arrival_time=datetime(2026, 12, 10, 7, 30),
        no_of_seats=3,
        driver=driver,
    )
    ride_system.add_ride(corrected_ride, driver)

    assert corrected_ride in ride_system.rides
    assert len(ride_system.rides) == 1


@pytest.mark.parametrize("invalid_seats", [0, -1, -5])
def test_non_positive_seats_error(
    driver: Driver,
    invalid_seats: int,
) -> None:

    with pytest.raises(ValueError, match="Number of seats must be greater than zero."):
        Ride(
            id=103,
            start_location=driver.pickup_location,
            target_university="Uniwersytet Bielsko-Bialski",
            arrival_time=datetime(2026, 12, 10, 7, 30),
            no_of_seats=invalid_seats,
            driver=driver,
        )


def test_add_duplicate_ride_error(
    ride_system: RideSystem,
    valid_ride: Ride,
    driver: Driver,
) -> None:

    ride_system.add_ride(valid_ride, driver)

    with pytest.raises(ValueError, match="Ride already exists"):
        ride_system.add_ride(valid_ride, driver)

    assert len(ride_system.rides) == 1


def test_anouthorized_driver_creating_ride_error(
    ride_system: RideSystem,
    valid_ride: Ride,
    notification_mock: MockNotificationSender,
) -> None:

    other_driver = Driver(
        id=99,
        name="Marek Zły",
        email="marek@example.com",
        pickup_location="Inna 10, Bielsko-Biała",
        notification_sender=notification_mock,
    )

    with pytest.raises(PermissionError):
        ride_system.add_ride(valid_ride, other_driver)

    assert valid_ride not in ride_system.rides