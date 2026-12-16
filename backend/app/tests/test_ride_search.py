from datetime import datetime

import pytest

from app.domain import (
    Driver,
    Passenger,
    Ride,
    RideStatus,
    RideSystem,
    MockNotificationSender,
    RideSearchCriteria,
    InvalidSearchCriteriaException
)

def _make_driver(driver_id: int = 1) -> Driver:
    return Driver(
        id=driver_id,
        name="Jan",
        email="jan@example.com",
        pickup_location="A",
        notification_sender=MockNotificationSender()
    )


def _make_passenger(passenger_id: int = 2) -> Passenger:
    return Passenger(
        id=passenger_id,
        name="Anna",
        email="anna@example.com",
        pickup_location="B",
        notification_sender=MockNotificationSender()
    )




def _make_ride(driver: Driver, no_of_seats: int = 4, ride_id: int = 10, target_university: str = "Uniwersytet Bielsko-Bialski", arrival_time: datetime = datetime(2026, 10, 1, 8, 0)) -> Ride:
    return Ride(
        id=ride_id,
        start_location="A",
        target_university=target_university,
        arrival_time=arrival_time,
        no_of_seats=no_of_seats,
        driver=driver,
    )

def test_search_rides_returns_matching_rides_sorted_by_arrival_time():
    # Arrange
    driver = _make_driver()
    system = RideSystem()
    later_ride = _make_ride(driver, arrival_time=datetime(2026, 10, 1, 9, 0), ride_id=1)
    earlier_ride = _make_ride(driver, arrival_time=datetime(2026, 10, 1, 8, 0), ride_id=2)
    other_university_ride = _make_ride(driver, target_university="Other University", ride_id=3, arrival_time=datetime(2026, 10, 1, 7, 0))
    system.add_ride(later_ride, driver)
    system.add_ride(earlier_ride, driver)
    system.add_ride(other_university_ride, driver)

    criteria = RideSearchCriteria(
        pickup_location="Testowa 2, Bielsko-Biała",
        target_university="Uniwersytet Bielsko-Bialski"
    )

    # Act
    matches = system.search_rides(criteria)

    # Assert
    assert [match.ride for match in matches] == [earlier_ride, later_ride]

def test_search_rides_excludes_cancelled_and_finished_rides():
    # Arrange
    driver = _make_driver()
    system = RideSystem()
    planned_ride = _make_ride(driver, ride_id=1)
    cancelled_ride = _make_ride(driver, ride_id=2)
    finished_ride = _make_ride(driver, ride_id=3)

    system.add_ride(planned_ride, driver)
    system.add_ride(cancelled_ride, driver)
    system.add_ride(finished_ride, driver)

    system.delete_ride(cancelled_ride, driver)
    finished_ride.status = RideStatus.FINISHED

    criteria = RideSearchCriteria(
        pickup_location="Testowa 2, Bielsko-Biała",
        target_university="Uniwersytet Bielsko-Bialski"
    )

    # Act
    matches = system.search_rides(criteria)

    # Assert
    assert [match.ride for match in matches] == [planned_ride]

def test_search_rides_excludes_full_rides():
    # Arrange
    driver = _make_driver()
    system = RideSystem()
    passenger_1 = _make_passenger(passenger_id=50)
    passenger_2 = _make_passenger(passenger_id=51)

    full_ride = _make_ride(driver, no_of_seats=2, ride_id=1)
    ride_with_two_free_seats = _make_ride(driver, no_of_seats=3, ride_id=2)

    system.add_ride(full_ride, driver)
    system.add_ride(ride_with_two_free_seats, driver)

    system.submit_reservation(full_ride, passenger_1)
    system.add_passenger(full_ride, passenger_1)
    system.submit_reservation(full_ride, passenger_2)

    system.submit_reservation(ride_with_two_free_seats, passenger_1)

    criteria = RideSearchCriteria(
        pickup_location="Testowa 2, Bielsko-Biała",
        target_university="Uniwersytet Bielsko-Bialski"
    )

    # Act
    matches = system.search_rides(criteria)

    # Assert
    assert [match.ride for match in matches] == [ride_with_two_free_seats]

def test_search_rides_returns_empty_list_when_no_rides_match():
    # Arrange
    driver = _make_driver()
    system = RideSystem()
    system.add_ride(_make_ride(driver, ride_id=1), driver)

    criteria = RideSearchCriteria(
        pickup_location="Testowa 2, Bielsko-Biała",
        target_university="Other University"
    )

    # Act
    matches = system.search_rides(criteria)

    # Assert
    assert matches == []

@pytest.mark.parametrize(
    ("pickup_location", "target_university"),
    [
        ("", "Uniwersytet Bielsko-Bialski"),
        ("    ", "Uniwersytet Bielsko-Bialski"),
        ("Testowa 2, Bielsko-Biała", ""),
        ("Testowa 2, Bielsko-Biała", "    ")
    ]
)
def test_search_rides_raises_exception_for_invalid_search_criteria(pickup_location, target_university):
    # Arrange
    criteria = RideSearchCriteria(
        pickup_location=pickup_location,
        target_university=target_university
    )
    system = RideSystem()

    # Act & Assert
    with pytest.raises(InvalidSearchCriteriaException):
        system.search_rides(criteria)