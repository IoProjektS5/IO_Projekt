# Demo działania fragmentu kodu zaimplementowanego zgodnie z diagramem UML

```
python .\demo.py
[KIEROWCA Jan Kowalski] Tworzy przejazd #101: Przykładowa 1, Bielsko-Biała -> Uniwersytet Bielsko-Bialski (2026-12-10 07:30)

[PASAŻER Anna Nowak] Wysyła rezerwację przejazdu...
 - [POWIADOMIENIE] DRIVER Jan Kowalski otrzymał(a) powiadomienie: new_reservation - Nowa rezerwacja od Anna Nowak (miejsce odbioru: Testowa 2, Bielsko-Biała).

[KIEROWCA Jan Kowalski] Odrzuca rezerwację...
 - [POWIADOMIENIE] PASSENGER Anna Nowak otrzymał(a) powiadomienie: reservation_rejected - Twoja rezerwacja na przejazd 101 (Przykładowa 1, Bielsko-Biała -> Uniwersytet Bielsko-Bialski) została odrzucona.

[PASAŻER Piotr Wiśniewski] Wysyła rezerwację przejazdu...
 - [POWIADOMIENIE] DRIVER Jan Kowalski otrzymał(a) powiadomienie: new_reservation - Nowa rezerwacja od Piotr Wiśniewski (miejsce odbioru: Kolorowa 3, Bielsko-Biała).

[KIEROWCA Jan Kowalski] Akceptuje rezerwację od Piotr Wiśniewski...
 - [POWIADOMIENIE] PASSENGER Piotr Wiśniewski otrzymał(a) powiadomienie: reservation_accepted - Twoja rezerwacja na przejazd 101 (Przykładowa 1, Bielsko-Biała -> Uniwersytet Bielsko-Bialski) została zaakceptowana.
 - [GRAPHHOPPER] Trasa przeliczona: Przykładowa 1, Bielsko-Biała -> Kolorowa 3, Bielsko-Biała -> Uniwersytet Bielsko-Bialski (25 min, 14.8 km)

[PASAŻER Katarzyna Zielińska] Wysyła rezerwację przejazdu...
 - [POWIADOMIENIE] DRIVER Jan Kowalski otrzymał(a) powiadomienie: new_reservation - Nowa rezerwacja od Katarzyna Zielińska (miejsce odbioru: Słoneczna 4, Bielsko-Biała).

[KIEROWCA Jan Kowalski] Akceptuje rezerwację od Katarzyna Zielińska...
 - [POWIADOMIENIE] PASSENGER Katarzyna Zielińska otrzymał(a) powiadomienie: reservation_accepted - Twoja rezerwacja na przejazd 101 (Przykładowa 1, Bielsko-Biała -> Uniwersytet Bielsko-Bialski) została zaakceptowana.
 - [POWIADOMIENIE] PASSENGER Piotr Wiśniewski otrzymał(a) powiadomienie: reservation_accepted - Rezerwacja pasażera Katarzyna Zielińska na przejazd 101 (Przykładowa 1, Bielsko-Biała -> Uniwersytet Bielsko-Bialski) została zaakceptowana.
 - [GRAPHHOPPER] Trasa przeliczona: Przykładowa 1, Bielsko-Biała -> Kolorowa 3, Bielsko-Biała, Słoneczna 4, Bielsko-Biała -> Uniwersytet Bielsko-Bialski (30 min, 17.1 km)

[KIEROWCA Jan Kowalski] Edytuje przejazd, zmieniając godzinę przyjazdu na 07:45...
 - [POWIADOMIENIE] PASSENGER Piotr Wiśniewski otrzymał(a) powiadomienie: ride_edited - Kierowca Jan Kowalski zmienił szczegóły przejazdu 101 (Przykładowa 1, Bielsko-Biała -> Uniwersytet Bielsko-Bialski).
 - [POWIADOMIENIE] PASSENGER Katarzyna Zielińska otrzymał(a) powiadomienie: ride_edited - Kierowca Jan Kowalski zmienił szczegóły przejazdu 101 (Przykładowa 1, Bielsko-Biała -> Uniwersytet Bielsko-Bialski).
 - [GRAPHHOPPER] Trasa przeliczona: Przykładowa 1, Bielsko-Biała -> Kolorowa 3, Bielsko-Biała, Słoneczna 4, Bielsko-Biała -> Uniwersytet Bielsko-Bialski (30 min, 17.1 km)

[PASAŻER Piotr Wiśniewski] Rezygnuje z przejazdu...
 - [POWIADOMIENIE] DRIVER Jan Kowalski otrzymał(a) powiadomienie: passenger_resigned - Piotr Wiśniewski zrezygnował z udziału w przejeździe 101 (Przykładowa 1, Bielsko-Biała -> Uniwersytet Bielsko-Bialski).
 - [POWIADOMIENIE] PASSENGER Katarzyna Zielińska otrzymał(a) powiadomienie: passenger_resigned - Piotr Wiśniewski zrezygnował z udziału w przejeździe 101 (Przykładowa 1, Bielsko-Biała -> Uniwersytet Bielsko-Bialski).
 - [GRAPHHOPPER] Trasa przeliczona: Przykładowa 1, Bielsko-Biała -> Słoneczna 4, Bielsko-Biała -> Uniwersytet Bielsko-Bialski (25 min, 14.8 km)

[KIEROWCA Jan Kowalski] Anuluje przejazd...
 - [POWIADOMIENIE] PASSENGER Katarzyna Zielińska otrzymał(a) powiadomienie: ride_cancelled - Kierowca Jan Kowalski anulował przejazd 101 (Przykładowa 1, Bielsko-Biała -> Uniwersytet Bielsko-Bialski).
```