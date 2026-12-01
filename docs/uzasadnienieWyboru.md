**Wzorzec:** **Obserwator** **(Observer)**

Kontekst w projekcie: Kiedy kierowca edytuje lub odwołuje przejazd, system musi wysłać powiadomienia do wszystkich zapisanych pasażerów. Kiedy pasażer zrezygnuje, kierowca jest o tym informowany. Kiedy przyjdzie nowa rezerwacja, kierowca dostaje powiadomienie. 

Rozwiązanie: Obiekt Przejazd staje się podmiotem. Pasażerowie i Kierowca subskrybują ten przejazd. Gdy tylko status przejazdu się zmieni, obiekt automatycznie wyzwala metodę u wszystkich subskrybentów.

**Jaki problem** **rozwiązuje ten wzorzec?**

W systemie mamy do czynienia z ciągłą komunikacją i dynamicznie zmieniającymi się stanami przejazdu. Bez wzorca Obserwator, klasa reprezentująca przejazd musiałaby sama zarządzać  przejazdami

Problem (tight coupling): Klasa Przejazd byłaby ściśle uzależniona od klas odpowiedzialnych za wysyłkę wiadomości. W przypadku modyfikacji lub rozwoju projektu musielibyśmy za każdym razem modyfikować kod samego przejazdu. Narusza to Zasadę Open/Closed Principle i Single responsibility principle.

**W którym miejscu systemu zostanie zastosowany?**

Wzorzec zostanie zaimplementowany w warstwie logiki biznesowej bezpośrednio.

Podmiot: Będzie nim klasa Przejazd. Będzie ona przechowywać listę subskrybentów i metody.

Obserwatorzy: Będą nimi obiekty reprezentujące interfejsy powiadomień

Miejsce akcji: Kiedy tylko status Przejazdu zmieni się obiekt Przejazd automatycznie poinformuje wszystkich zapisanych obserwatorów. Oni z kolei sami zdecydują, co zrobić.

**Dlaczego wybrano właśnie ten wzorzec?** 

Luźne powiązania (Loose Coupling): Klasa Przejazd nie musi wiedzieć jak wysłać powiadomienie, ani kto dokładnie je odbiera. Ona tylko informuje o zdarzeniu. Dzięki temu możemy dodawać nowe typy powiadomień.

Dynamiczność: Pasażer subskrybuje tylko ten konkretny przejazd, na który się zapisał. Kiedy przejazd się odbędzie, subskrypcja jest usuwana.

Zdarzenia asynchroniczne: Wzorzec Obserwator pozwala na natychmiastową reakcję systemu w tle, bez blokowania akcji wykonywanej przez kierowcę.

**Diagram klas UML**
![](UML/UML.png)
