from datetime import datetime

from app.domain import (
    Driver,
    MockNotificationSender,
    MockRoutePlanner,
    Passenger,
    Ride,
    RideSystem,
    RouteUpdater
)

def print_log(
        notification_mock: MockNotificationSender,
        route_planner_mock: MockRoutePlanner,
) -> None:
    for entry in notification_mock.pop_new():
        receipient = entry.recipient
        role = type(receipient).__name__.upper()
        name = getattr(receipient, "name", "System")
        print(
            f" - [POWIADOMIENIE] {role} {name} otrzymał(a) powiadomienie: "
            f"{entry.notification.type.value} - {entry.notification.content}"
        )

    while route_planner_mock.recalculation_history:
        route = route_planner_mock.recalculation_history.pop(0)
        stops = ", ".join(route["stops"]) if route["stops"] else "No stops"
        print(
            f" - [GRAPHHOPPER] Trasa przeliczona: {route['start']} -> {stops} -> {route['destination']}"
            f" ({route['estimated_duration_min']} min, {route['distance_km']} km)"
        )

def main() -> None:
    notification_mock = MockNotificationSender()
    route_planner_mock = MockRoutePlanner()
    route_updater = RouteUpdater(route_planner=route_planner_mock)

    system = RideSystem(default_observers=[route_updater])

    driver1 = Driver(
        id=1,
        name="Jan Kowalski",
        email="jan.kowalski@example.com",
        pickup_location="Przykładowa 1, Bielsko-Biała",
        notification_sender=notification_mock
    )


    passenger1 = Passenger(
        id=2,
        name="Anna Nowak",
        email="anna.nowak@example.com",
        pickup_location="Testowa 2, Bielsko-Biała",
        notification_sender=notification_mock
    )

    passenger2 = Passenger(
        id=3,
        name="Piotr Wiśniewski",
        email="piotr.wisniewski@example.com",
        pickup_location="Kolorowa 3, Bielsko-Biała",
        notification_sender=notification_mock
    )

    passenger3 = Passenger(
        id=4,
        name="Katarzyna Zielińska",
        email="katarzyna.zielinska@example.com",
        pickup_location="Słoneczna 4, Bielsko-Biała",
        notification_sender=notification_mock
    )

    ride1 = Ride(
        id=101,
        start_location=driver1.pickup_location,
        target_university="Uniwersytet Bielsko-Bialski",
        arrival_time=datetime(2026, 12, 10, 7, 30),
        no_of_seats=3,
        driver=driver1
    )

    print(
        f"[KIEROWCA {driver1.name}] Tworzy przejazd #{ride1.id}: "
        f"{ride1.start_location} -> {ride1.target_university} ({ride1.arrival_time:%Y-%m-%d %H:%M})"
    )
    system.add_ride(ride1, driver1)
    print_log(notification_mock, route_planner_mock)

    print(f"\n[PASAŻER {passenger1.name}] Wysyła rezerwację przejazdu...")
    system.submit_reservation(ride1, passenger1)
    print_log(notification_mock, route_planner_mock)

    print(f"\n[KIEROWCA {driver1.name}] Odrzuca rezerwację...")
    system.reject_reservation(ride1, passenger1)
    print_log(notification_mock, route_planner_mock)

    print(f"\n[PASAŻER {passenger2.name}] Wysyła rezerwację przejazdu...")
    system.submit_reservation(ride1, passenger2)
    print_log(notification_mock, route_planner_mock)

    print(f"\n[KIEROWCA {driver1.name}] Akceptuje rezerwację od {passenger2.name}...")
    system.add_passenger(ride1, passenger2)
    print_log(notification_mock, route_planner_mock)

    print(f"\n[PASAŻER {passenger3.name}] Wysyła rezerwację przejazdu...")
    system.submit_reservation(ride1, passenger3)
    print_log(notification_mock, route_planner_mock)

    print(f"\n[KIEROWCA {driver1.name}] Akceptuje rezerwację od {passenger3.name}...")
    system.add_passenger(ride1, passenger3)
    print_log(notification_mock, route_planner_mock)

    print(f"\n[KIEROWCA {driver1.name}] Edytuje przejazd, zmieniając godzinę przyjazdu na 07:45...")
    system.edit_ride(ride1, driver1, {"arrival_time": datetime(2026, 12, 10, 7, 45)})
    print_log(notification_mock, route_planner_mock)

    print(f"\n[PASAŻER {passenger2.name}] Rezygnuje z przejazdu...")
    system.remove_passenger(ride1, passenger2)
    print_log(notification_mock, route_planner_mock)

    print(f"\n[KIEROWCA {driver1.name}] Anuluje przejazd...")
    system.delete_ride(ride1, driver1)
    print_log(notification_mock, route_planner_mock)

if __name__ == "__main__":
    main()