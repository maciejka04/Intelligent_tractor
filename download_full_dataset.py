import zipfile
import os
import gdown


def download_datasets(url):
    confirmation = input(
        "Czy na pewno chcesz pobrać cały dataset? (Potrzebne są 2 GB miejsca na dysku) (Y/N): ")
    if confirmation.strip().lower() != 'y':
        print("Pobieranie anulowane.")
        return
    print("Pobieram dataset z Dysku Google...")
    gdown.download(url, output="datasets.zip", quiet=False, fuzzy=True)
    print(f"Dataset pobrany pomyślnie!")

    print(f"Rozpakowuję dataset...")
    os.makedirs("datasets", exist_ok=True)
    with zipfile.ZipFile("datasets.zip", "r") as zip_file:
        zip_file.extractall()
    print("Rozpakowano pomyślnie!")

    print(f"Usuwam plik zip...")
    os.remove("datasets.zip")
    if os.path.exists("datasets.zip"):
        print("Nie udało się usunąć pliku zip. Usuń go ręcznie.")
    else:
        print("Plik zip usunięty pomyślnie!")


download_datasets(
    "https://drive.google.com/file/d/1YlKUU0KFZV6ZNkXDwrj9sIRcvJUkAGnR/view?usp=sharing")
