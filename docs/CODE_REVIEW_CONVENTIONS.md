# Konwencje przeglądu zmian

Dokument określa zasady przeglądu zmian w Axilentrze. Dotyczy kodu, testów,
dokumentacji, tutoriali, benchmarków i automatyzacji. Przegląd mogą wspierać
narzędzia oparte na LLM, ale nie zastępują one oceny człowieka ani wymaganych
testów. Za zaakceptowane zmiany odpowiadają osoby uczestniczące w przeglądzie.

## Spis treści

- [Cele i zasady](#cele-i-zasady)
- [Przygotowanie pull requesta](#przygotowanie-pull-requesta)
- [Zakres przeglądu](#zakres-przeglądu)
- [Komentarze i rozwiązywanie uwag](#komentarze-i-rozwiązywanie-uwag)
- [Udział narzędzi LLM](#udział-narzędzi-llm)
- [Zakończenie przeglądu](#zakończenie-przeglądu)

## Cele i zasady

Przegląd ma wykrywać błędy i regresje, weryfikować zgodność ze standardami
projektu oraz pomagać w utrzymaniu czytelnej dokumentacji i kodu. Krytykuj
zmianę, nie jej autora; wyjaśnij przyczynę uwagi i jej możliwe skutki.
Komentuj kwestie istotne dla poprawności, bezpieczeństwa, użyteczności lub
utrzymania. Automatyczny linter nie zastępuje przeglądu, ale nie trzeba
powielać jego oczywistych komunikatów.

Utrzymuj pull requesty możliwie niewielkie i spójne tematycznie, bez sztywnego
limitu liczby linii. Kod i testy powinny pozostać razem, a dokumentacja,
tutoriale i benchmarki w osobnych commitach, gdy mają zastosowanie. Całość
wymagana do ukończenia funkcji należy jednak do tego samego PR. Szczegóły
opisują [konwencje commitów](COMMIT_CONVENTIONS.md#commit-granularity).

## Przygotowanie pull requesta

1. Autor przegląda własny diff, usuwa przypadkowe pliki i opisuje cel,
   zakres, powiązane zgłoszenia, ryzyka oraz sposób odtworzenia weryfikacji.
   Tytuł i opis PR oraz opis wykonanych testów i wyniki walidacji są po polsku.
2. Autor uruchamia kontrole odpowiednie do zmiany, w szczególności
   `make check`, a dla dokumentacji również `make docs-check`. Podaje wyniki
   i powody pominięcia kontroli. CI wykonuje walidację Pythona 3.12–3.14 oraz
   budowanie dokumentacji; nie należy przypisywać mu testów, których nie
   wykonuje.
3. Przy zmianach metod numerycznych autor korzysta z
   [listy kontrolnej implementacji](IMPLEMENTATION_CHECKLIST.md), wskazuje
   źródła odniesienia, kryteria porównania, tolerancje i ograniczenia.
4. Autor prosi o przegląd zgodnie z praktyką projektu. Weryfikacja przez LLM
   jest opcjonalnym wsparciem, a nie warunkiem zastępującym recenzję człowieka.

## Zakres przeglądu

Recenzent sprawdza kwestie mające zastosowanie do danej zmiany:

- **Poprawność i kontrakt:** zgodność z opisem PR, przypadki brzegowe,
  walidację danych i błędy. Dla interfejsów publicznych także domyślne
  wartości, kształty, typy danych, osie, wyjątki i zgodność API.
- **Metody numeryczne:** definicję i wariant metody, źródło oczekiwanych
  wyników niezależne od badanego kodu, uzasadnione tolerancje, zachowanie
  dla `NaN` i nieskończoności oraz warunki brzegowe. Stosuj
  [standard walidacji numerycznej](NUMERICAL_VALIDATION_STANDARD.md).
- **Backendy i zależności:** zgodność kontraktu obsługiwanych backendów,
  mapowanie argumentów i wyników adaptera oraz zachowanie przy braku
  zależności opcjonalnych. Odwołuj się do
  [polityki zależności](DEPENDENCY_POLICY.md).
- **Testy:** czy obejmują zmianę zachowania i regresje, są niezależne i
  deterministyczne oraz nie zastępują odniesienia numerycznego wynikami
  wygenerowanymi przez ten sam kod.
- **Dokumentację i tutoriale:** zgodność docstringów i dokumentacji API z
  kodem, ograniczenia i źródła teorii, a dla funkcji dostępnych użytkownikowi
  wymagany tutorial. Wyniki uruchomienia notebooków należy podać osobno;
  CI ich obecnie nie wykonuje.
- **Wydajność:** dla deklaracji poprawy lub istotnej zmiany algorytmu,
  backendu albo alokacji sprawdź pomiary zgodne z
  [konwencjami benchmarków](BENCHMARKING_CONVENTIONS.md), w tym porównywalność
  wyników, środowisko i ograniczenia. Nie wnioskuj o szybkości z samego kodu.
- **Bezpieczeństwo i utrzymywalność:** walidację wejścia, obsługę błędów,
  przypadkowe ujawnienie sekretów, skutki operacji na plikach oraz zgodność
  z architekturą i konwencjami projektu.

Nie traktuj planów z roadmapy ani proponowanych ADR jako istniejącej
funkcjonalności. Weryfikuj twierdzenia względem bieżącej implementacji.

## Komentarze i rozwiązywanie uwag

Używaj prefiksów, aby jasno wskazać intencję komentarza:

| Prefiks | Znaczenie |
| --- | --- |
| `blocker:` lub `issue:` | Problem wymagający rozwiązania przed scaleniem; podaj warunki, skutek i miejsce w kodzie. |
| `question:` | Prośba o wyjaśnienie; jeśli odpowiedź ujawni problem, ustalcie jego dalsze kroki. |
| `suggestion:` | Propozycja poprawy; zaznacz, jeśli jest nieblokująca. |
| `nit:` | Drobna uwaga nieblokująca. |
| `thought:` | Obserwacja lub pomysł do rozważenia, nieblokujący. |
| `praise:` | Wskazanie wartościowego rozwiązania, nieblokujące. |

O ile to możliwe, podaj przykład wejścia, warunki wystąpienia i wpływ na
użytkownika. Niepewność lub brak kontekstu należy zaznaczyć zamiast
przedstawiać przypuszczenie jako fakt. Propozycja kodu jest pomocna tylko
wtedy, gdy recenzent może uzasadnić jej poprawność.

Autor odpowiada na uwagi merytorycznie, poprawia potwierdzone problemy i
wyjaśnia odrzucone sugestie. Nie zamykaj wątku blokującego bez wyjaśnienia,
jak został rozwiązany. Nierozstrzygnięte kwestie można omówić poza PR, ale
decyzję i jej uzasadnienie należy zapisać w PR.

## Udział narzędzi LLM

LLM może pomóc w analizie diffu, testów, dokumentacji i przypadków
brzegowych. Jego uwagi wymagają sprawdzenia względem kodu, standardów i
wyników testów. Narzędzie nie powinno zgłaszać spekulacji jako
potwierdzonych błędów, wymyślać wyników pomiarów ani deklarować wykonania
kontroli, których nie uruchomiono. Dla niejasnych kwestii użyj `question:`
i podaj brakujący kontekst.

Nie przekazuj narzędziom nieuprawnionym do ich przetwarzania sekretów ani
innych poufnych danych. LLM nie podejmuje ostatecznej decyzji o scaleniu.
Autor pozostaje odpowiedzialny za weryfikację również wtedy, gdy komentarz
lub proponowaną poprawkę przygotował model.

## Zakończenie przeglądu

Przed scaleniem sprawdź, czy rozwiązano problemy blokujące, wymagane kontrole
przeszły lub ograniczenia zostały jawnie przedstawione, a dokumentacja i
testy odpowiadają zmianie. Komentarze nieblokujące można pozostawić po
odnotowaniu decyzji. Zatwierdzenie i scalenie podlegają uprawnieniom oraz
ochronie gałęzi skonfigurowanym w repozytorium; nie zakładaj konkretnej
liczby wymaganych zatwierdzeń.
