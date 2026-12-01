# Opis i wizja systemu

System wspólnych dojazdów na uczelnię umożliwia studentom tworzenie, wyszukiwanie i dołączanie do grup, w celu organizacji tras, którymi wspólnie udają się na uczelnię.
Użytkownicy dzięki podaniu swoich lokalizacji, w których będą oczekiwać na kierowcę (bądź z której będą wyjeżdzać – w przypadku kierowców) otrzymują poglądową trasę, na podstawie, której wiedzą, o której godzinie powinni być gotowi do rozpoczęcia trasy (z odpowiednich punktów dla każdego kierowcy i pasażera) tak, aby zdążyli dotrzeć na określoną godzinę w danym dniu.
Każdy członek grupy musi przed określonym czasem przed optymalnym czasem wyjazdu potwierdzić swoją obecność danego dnia w trasie – trasa jest dynamicznie ustalana na podstawie lokalizacji potwierdzonych uczestników.

# Aktorzy

- Kierowca – student, który tworzy grupę, wybiera miejsce docelowe (uczelnię) oraz inne stałe parametry oraz nią zarządza
- Pasażer – student, który wyszukuje i dołącza do grupy, mając zadeklarowane swoje miejsce oczekiwania na kierowcę
- Administrator – osoba zarządzająca systemem, która blokuje konta użytkowników łamiących regulamin, usuwa nieodpowiednie przejazdy i przegląda zgłoszenia użytkowników
- System wyznaczania tras – zewnętrzny system, który na podstawie lokalizacji kierowcy i pasażerów wyznacza poglądową trasę i określa godziny wyjazdu kierowcy, przybycia pasażerów na zadeklarowane miejsca oraz szacunkowy czas i długość trasy
- Usługa e-mail – zewnętrzny system, który wysyła użytkownikom linki aktywacyjne oraz powiadomienia