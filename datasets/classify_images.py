import os
from google import genai
from time import sleep
from google.genai import types

API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise ValueError(
        "Brak klucza do API w zmiennej systemowej GOOGLE_API_KEY.")

FREE_FLASH_DELAY = 60/10
FREE_PRO_DELAY = 60/5
PRO_DELAY = 60/30

BATCH_SIZE = 20
MAX_REQUESTS = 50

DELAY = PRO_DELAY  # FREE_FLASH_DELAY lub FREE_PRO_DELAY lub PRO_DELAY
# "gemini-2.5-pro-preview-05-06" lub "gemini-2.5-pro-exp-03-25" lub "gemini-2.5-flash-preview-04-17"
MODEL = "gemini-2.5-pro-preview-05-06"
PROMPT = ["Dla każdego z poniższych zdjęć oceń dojrzałość przedstawionego warzywa (",
          ") i przypisz mu wartość u (niedojrzałe) lub r (dojrzałe). \nZwróć same odpowiedzi w formacie: <wartość>_<numer_pliku>. Nie pisz żadnego tekstu, jedynie odpowiedzi w podanym wcześniej formacie.\n"]

client = genai.Client(api_key=API_KEY)


def vegetable_name(path):
    if "tomato" in path:
        return "pomidor"
    elif "pumpkin" in path:
        return "dynia zielona"
    else:
        raise ValueError("Nieznane warzywo")


def load_image_binary(image_path):
    with open(image_path, "rb") as f:
        return f.read()


def count_files(tomatoes_paths, pumpkins_paths):
    files_nr = 0
    for path in tomatoes_paths + pumpkins_paths:
        images = [image for image in os.listdir(path) if image.endswith(
            ".jpg") and not image.startswith("r") and not image.startswith("u")]
        if images == []:
            continue
        files_nr += len(images)
    return files_nr


def classify_images_from_dataset():

    # Ścieżki do folderów ze zdjęciami
    tomatoes_paths = [os.path.join("vegetables", type, "tomato") for type in [
        "train", "test", "validation"]]
    pumpkins_paths = [os.path.join("vegetables", type, "pumpkin") for type in [
        "train", "test", "validation"]]

    files_nr = count_files(tomatoes_paths, pumpkins_paths)
    print(files_nr)
    # Klasyfikacja obrazów z datasetu i modyfikacja nazw plików
    progress = 0
    for path in tomatoes_paths + pumpkins_paths:
        images = [image for image in os.listdir(path) if image.endswith(
            ".jpg") and not image.startswith(".") and image.count("_") == 0]
        if images == []:
            continue
        vegetable = vegetable_name(path)

        for i in range(0, len(images), BATCH_SIZE):
            progress += 1
            if progress > MAX_REQUESTS:
                return
            if len(images[i:]) <= BATCH_SIZE:
                batch_images = images[i:]
            else:
                batch_images = images[i:i + BATCH_SIZE]
            images_bytes = []

            for image in batch_images:
                image_path = os.path.join(path, image)
                images_bytes.append(types.Part.from_bytes(
                    data=load_image_binary(image_path), mime_type="image/jpeg"))

            # Wysyłanie zapytania do modelu
            full_contents = [PROMPT[0] +
                             vegetable + PROMPT[1]] + images_bytes
            predictions = client.models.generate_content(
                model=MODEL, contents=full_contents).text.strip().split("\n")

            print(predictions)

            for prediction, image_file in zip(predictions, batch_images):
                pred_val = prediction.split("_")[0].lower()
                if not pred_val == "u" and not pred_val == "r":
                    raise ValueError(prediction)

                # Zmiana nazwy pliku
                old_filename = os.path.basename(os.path.join(path, image_file))
                new_filename = f"{pred_val}_{image_file}"
                os.rename(os.path.join(path, old_filename),
                          os.path.join(path, new_filename))

            print(f"Postęp: {(progress/(files_nr/BATCH_SIZE)):.2%}")
            sleep(DELAY)


classify_images_from_dataset()
