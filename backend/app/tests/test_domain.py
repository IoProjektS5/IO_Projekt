from datetime import datetime

import pytest

from app.domain import (
    Driver,
    Passenger,
    Ride,
    RideStatus,
    NotificationType,
    RouteUpdater,
    RideSystem,
    MockNotificationSender,
    MockRoutePlanner,
    NoSeatsAvailableException,
    UnauthorizedDriverException,
    SeatsBelowReservationCountException,
    InvalidSeatCountException,
    RideAlreadyExistsException,
    RideNotFoundException
)


def _make_driver(sender: MockNotificationSender, driver_id: int = 1) -> Driver:
    return Driver(
        id=driver_id,
        name="Jan",
        email="jan@gmail.com",
        pickup_location="A",
        notification_sender=sender,
    )


def _make_passenger(sender: MockNotificationSender, passenger_id: int = 2) -> Passenger:
    return Passenger(
        id=passenger_id,
        name="Anna",
        email="anna@gmail.com",
        pickup_location="B",
        notification_sender=sender,
    )


def _make_ride(driver: Driver, no_of_seats: int = 2, ride_id: int = 10) -> Ride:
    return Ride(
        id=ride_id,
        start_location="A",
        target_university="Uniwersytet",
        arrival_time=datetime(2025, 1, 1, 8, 0),
        no_of_seats=no_of_seats,
        driver=driver,
    )


def test_submit_reservation_adds_pending_and_notifies_driver():
    # Arrange
    driver_sender = MockNotificationSender()
    passenger_sender = MockNotificationSender()
    driver = _make_driver(driver_sender)
    passenger = _make_passenger(passenger_sender)
    ride = _make_ride(driver, no_of_seats=2)

    # Act
    ride.submit_reservation(passenger)

    # Assert
    assert passenger in ride.pending_passengers
    assert passenger not in ride.passengers
    assert len(driver_sender.sent_notifications) == 1

    sent = driver_sender.sent_notifications[0]
    assert sent.recipient == driver
    assert sent.notification.type == NotificationType.NEW_RESERVATION
    assert passenger_sender.sent_notifications == []


def test_submit_reservation_raises_when_no_seats_available():
    # Arrange
    driver_sender = MockNotificationSender()
    passenger_sender_1 = MockNotificationSender()
    passenger_sender_2 = MockNotificationSender()
    driver = _make_driver(driver_sender)
    passenger_1 = _make_passenger(passenger_sender_1, passenger_id=2)
    passenger_2 = _make_passenger(passenger_sender_2, passenger_id=3)
    ride = _make_ride(driver, no_of_seats=1)

    ride.submit_reservation(passenger_1)

    # Act & Assert
    with pytest.raises(NoSeatsAvailableException):
        ride.submit_reservation(passenger_2)

    # Assert
    assert passenger_2 not in ride.pending_passengers
    assert passenger_2 not in ride.passengers


def test_add_passenger_accepts_pending_reservation_and_recalculates_route():
    # Arrange
    driver_sender = MockNotificationSender()
    passenger_sender = MockNotificationSender()
    driver = _make_driver(driver_sender)
    passenger = _make_passenger(passenger_sender)
    ride = _make_ride(driver, no_of_seats=2)

    route_planner = MockRoutePlanner()
    route_updater = RouteUpdater(route_planner)
    ride.add_observer(route_updater)

    ride.submit_reservation(passenger)

    # Act
    ride.add_passenger(passenger)

    # Assert
    assert passenger in ride.passengers
    assert passenger not in ride.pending_passengers
    assert passenger in ride.observers

    assert len(passenger_sender.sent_notifications) == 1
    assert (
        passenger_sender.sent_notifications[0].notification.type
        == NotificationType.RESERVATION_ACCEPTED
    )

    assert len(driver_sender.sent_notifications) == 1
    assert (
        driver_sender.sent_notifications[0].notification.type
        == NotificationType.NEW_RESERVATION
    )

    assert len(route_planner.recalculation_history) == 1
    assert ride.route_schedule["ride_id"] == ride.id
    assert ride.route_schedule["stops"] == [passenger.pickup_location]


def test_reject_reservation_removes_pending_and_notifies_passenger():
    # Arrange
    driver_sender = MockNotificationSender()
    passenger_sender = MockNotificationSender()
    driver = _make_driver(driver_sender)
    passenger = _make_passenger(passenger_sender)
    ride = _make_ride(driver, no_of_seats=2)

    ride.submit_reservation(passenger)
    driver_sender.pop_new()  # czyścimy powiadomienie o nowej rezerwacji

    # Act
    ride.reject_reservation(passenger)

    # Assert
    assert passenger not in ride.pending_passengers
    assert passenger not in ride.passengers
    assert driver_sender.sent_notifications == []

    assert len(passenger_sender.sent_notifications) == 1
    assert (
        passenger_sender.sent_notifications[0].notification.type
        == NotificationType.RESERVATION_REJECTED
    )


def test_remove_passenger_removes_observer_and_notifies_others():
    # Arrange
    driver_sender = MockNotificationSender()
    passenger_sender = MockNotificationSender()
    driver = _make_driver(driver_sender)
    passenger = _make_passenger(passenger_sender)
    ride = _make_ride(driver, no_of_seats=2)

    route_planner = MockRoutePlanner()
    route_updater = RouteUpdater(route_planner)
    ride.add_observer(route_updater)

    ride.submit_reservation(passenger)
    ride.add_passenger(passenger)

    driver_sender.pop_new()
    passenger_sender.pop_new()
    route_planner.recalculation_history.clear()

    # Act
    ride.remove_passenger(passenger)

    # Assert
    assert passenger not in ride.passengers
    assert passenger not in ride.observers
    assert passenger_sender.sent_notifications == []

    assert len(driver_sender.sent_notifications) == 1
    assert (
        driver_sender.sent_notifications[0].notification.type
        == NotificationType.PASSENGER_RESIGNED
    )

    assert len(route_planner.recalculation_history) == 1


def test_edit_ride_by_non_driver_raises_unauthorized_driver_exception():
    # Arrange
    driver_sender = MockNotificationSender()
    other_driver_sender = MockNotificationSender()
    driver = _make_driver(driver_sender, driver_id=1)
    other_driver = _make_driver(other_driver_sender, driver_id=2)
    ride = _make_ride(driver, no_of_seats=2)

    # Act & Assert
    with pytest.raises(UnauthorizedDriverException):
        ride.edit_ride(other_driver, {"start_location": "X"})

    # Assert
    assert ride.start_location == "A"


def test_edit_ride_raises_when_seats_below_reserved_count():
    # Arrange
    driver_sender = MockNotificationSender()
    passenger_sender_1 = MockNotificationSender()
    passenger_sender_2 = MockNotificationSender()
    driver = _make_driver(driver_sender)
    passenger_1 = _make_passenger(passenger_sender_1, passenger_id=2)
    passenger_2 = _make_passenger(passenger_sender_2, passenger_id=3)
    ride = _make_ride(driver, no_of_seats=2)

    ride.submit_reservation(passenger_1)
    ride.submit_reservation(passenger_2)

    # Act & Assert
    with pytest.raises(SeatsBelowReservationCountException):
        ride.edit_ride(driver, {"no_of_seats": 1})

    # Assert
    assert ride.no_of_seats == 2


def test_edit_ride_raises_when_new_seats_is_zero():
    # Arrange
    driver_sender = MockNotificationSender()
    driver = _make_driver(driver_sender)
    ride = _make_ride(driver, no_of_seats=2)

    # Act & Assert
    with pytest.raises(InvalidSeatCountException):
        ride.edit_ride(driver, {"no_of_seats": 0})

    # Assert
    assert ride.no_of_seats == 2


def test_cancel_ride_sets_cancelled_status_and_notifies_passengers():
    # Arrange
    driver_sender = MockNotificationSender()
    passenger_sender = MockNotificationSender()
    driver = _make_driver(driver_sender)
    passenger = _make_passenger(passenger_sender)
    ride = _make_ride(driver, no_of_seats=2)

    ride.submit_reservation(passenger)
    ride.add_passenger(passenger)

    driver_sender.pop_new()
    passenger_sender.pop_new()

    # Act
    ride.cancel_ride(driver)

    # Assert
    assert ride.status == RideStatus.CANCELLED
    assert driver_sender.sent_notifications == []

    assert len(passenger_sender.sent_notifications) == 1
    assert (
        passenger_sender.sent_notifications[0].notification.type
        == NotificationType.RIDE_CANCELLED
    )


def test_ride_system_add_ride_adds_default_observers():
    # Arrange
    driver_sender = MockNotificationSender()
    driver = _make_driver(driver_sender)
    ride = _make_ride(driver, no_of_seats=2)

    route_planner = MockRoutePlanner()
    route_updater = RouteUpdater(route_planner)
    system = RideSystem(default_observers=[route_updater])

    # Act
    system.add_ride(ride, driver)

    # Assert
    assert ride in system.rides
    assert route_updater in ride.observers
    assert driver in ride.observers


def test_ride_system_add_ride_raises_when_ride_already_exists():
    # Arrange
    driver_sender = MockNotificationSender()
    driver = _make_driver(driver_sender)
    ride = _make_ride(driver, no_of_seats=2)
    system = RideSystem()
    system.add_ride(ride, driver)

    # Act & Assert
    with pytest.raises(RideAlreadyExistsException):
        system.add_ride(ride, driver)


def test_ride_system_raises_when_ride_not_found():
    # Arrange
    driver_sender = MockNotificationSender()
    passenger_sender = MockNotificationSender()
    driver = _make_driver(driver_sender)
    passenger = _make_passenger(passenger_sender)
    ride = _make_ride(driver, no_of_seats=2)
    system = RideSystem()

    # Act & Assert
    with pytest.raises(RideNotFoundException):
        system.submit_reservation(ride, passenger)


def test_ride_constructor_raises_when_seats_not_positive():
    # Arrange
    driver_sender = MockNotificationSender()
    driver = _make_driver(driver_sender)

    # Act & Assert
    with pytest.raises(InvalidSeatCountException):
        Ride(
            id=10,
            start_location="A",
            target_university="Uniwersytet",
            arrival_time=datetime(2025, 1, 1, 8, 0),
            no_of_seats=0,
            driver=driver,
        )