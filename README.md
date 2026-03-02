============================================================
                PROJEKT: INTELLIGENT TRACTOR
============================================================

1. OPIS PROJEKTU
----------------
Projekt "Intelligent Tractor" to zaawansowana symulacja autonomicznego
traktora pracującego na cyfrowym polu. Aplikacja łączy grafikę 2D 
(Pygame) z modułami sztucznej inteligencji, które odpowiadają za 
rozpoznawanie obrazu, planowanie upraw i podejmowanie decyzji o zbiorach.

2. GŁÓWNE MODUŁY I FUNKCJE AI
-----------------------------
* COMPUTER VISION (classification.py): 
  Wykorzystuje model ResNet18 (PyTorch) do analizy "widoku z kamery". 
  Traktor rozpoznaje rodzaj warzywa, typ gleby, wilgotność oraz oświetlenie.

* ALGORYTM GENETYCZNY (genetic_planting.py): 
  Optymalizuje układ nasadzeń na polu. Algorytm ewoluuje populację 
  układów roślin, aby znaleźć ten o najwyższym wskaźniku "fitness".

* DRZEWA DECYZYJNE ID3 (ID3.py): 
  System decydujący o tym, czy dany plon nadaje się do zbioru. 
  Analizuje parametry takie jak pogoda, dojrzałość, stan zdrowia 
  rośliny i poziom paliwa na podstawie historycznych danych CSV.

* SYMULACJA (main.py, setup.py, display.py): 
  Zarządza logiką poruszania się, zużyciem paliwa oraz interaktywnym 
  interfejsem użytkownika.


3. INSTALACJA I URUCHOMIENIE
----------------------------
1. Upewnij się, że masz zainstalowanego Pythona (zalecany 3.12).

2. Zainstaluj wymagane biblioteki:
    pip install -r requirements.txt --no-cache-dir

3. Uruchom program:
   python3 main.py

   
   UWAGI DLA UŻYTKOWNIKÓW MACOS
-------------------------------
W przypadku błędu "pygame.error: File is not a Windows BMP file", 
należy sprawdzić uprawnienia plików (xattr) lub przeinstalować 
pygame komendą: pip install pygame --no-cache-dir.

4. STEROWANIE
-------------
- STRZAŁKI / WSAD : Poruszanie traktorem.
- PRZYCISKI W PANELU:
  * Zbieraj pomidory/dynię/paprykę: Rozpoczyna zbiory.
  * Zatankuj: Kieruje traktor do stacji paliw.
  * Sadź rośliny (AG): Uruchamia algorytm genetyczny do planowania pola.


============================================================
