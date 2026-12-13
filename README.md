## Warunki wstępne
1. Zainstaluj **Docker Desktop**: https://docs.docker.com/desktop/ (upewnij się, że działa w tle przed uruchomieniem poleceń).
2. Sklonuj repozytorium: `git clone https://github.com/Weronikalos/expense-tracker.git`
3. Utwórz nową branch: `git checkout -b <dev-twoje_imie>`

## Instrukcja uruchomienia
1. Skopiuj lub zmień nazwę pliku `.env.example` na `.env` i ustaw własne wartości (np. zmień hasło do bazy danych).

2. Uruchom aplikację w tle:
   ```bash
   docker compose up -d
    ```

#### Co robi ta komenda:
- pobiera obrazu postgres:16 z Docker Hub (jeśli nie ma go jeszcze lokalnie)
- buduje obraz backend z pliku /backend/Dockerfile
- buduje obraz frontend z pliku /frontend/Dockerfile
- tworzy sieć, wolumen i uruchamia kontenery w tle

3. Sprawdź status kontenerów: `docker compose ps`.

4. Otwórz aplikację w przeglądarce pod adresem: http://localhost:8501/.

5. Opcjonalnie zatrzymaj utworzone kontenery za pomocą tej komendy `docker compose stop`.
