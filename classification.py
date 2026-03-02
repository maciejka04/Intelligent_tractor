import torch
import torchvision.transforms as transforms
import torchvision
import torch.nn as nn
import os
from PIL import Image
import sys


class MultiOutputResNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.base_model = torchvision.models.resnet18(weights="DEFAULT")
        int_features = self.base_model.fc.in_features
        self.base_model.fc = nn.Identity()
        self.fc_moisture = nn.Linear(int_features, 3)
        self.fc_soil = nn.Linear(int_features, 3)
        self.fc_lighting = nn.Linear(int_features, 2)

    def forward(self, x):
        x = self.base_model(x)
        moisture = self.fc_moisture(x)
        soil = self.fc_soil(x)
        lighting = self.fc_lighting(x)

        return moisture, soil, lighting


sys.modules["__main__"].MultiOutputResNet = MultiOutputResNet

device = torch.device("mps" if torch.backends.mps.is_available(
) else "cuda" if torch.cuda.is_available() else "cpu")
print(device)

if not os.path.exists("datasets/fields/test") or not os.path.exists("datasets/vegetables/test"):
    import subprocess
    print("Pobieranie datasetu...")
    subprocess.run(["python", "download_full_dataset.py"],
                   input="Y\n", text=True)

vegetables_transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))
])

fields_transform = transforms.Compose([
    transforms.Resize((136, 240)),
    transforms.ToTensor(),
    transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))
])


def classify_vegetables_images(images):
    model = torch.load("models/vegetables_model.pth",
                       map_location=device, weights_only=False)
    model.to(device)
    model.eval()

    images_tensors = []
    for image in images:
        image = Image.open(image).convert("RGB")
        tensor = vegetables_transform(image)
        images_tensors.append(tensor)

    batch = torch.stack(images_tensors)
    batch = batch.to(device)

    with torch.no_grad():
        outputs = model(batch)
        classifications = outputs.argmax(dim=1)
    return classifications.cpu().numpy()


def classify_fields_images(images):
    model = torch.load("models/fields_model.pth",
                       map_location=device, weights_only=False)
    model.to(device)
    model.eval()

    images_tensors = []
    for image in images:
        image = Image.open(image).convert("RGB")
        tensor = fields_transform(image)
        images_tensors.append(tensor)

    batch = torch.stack(images_tensors)
    batch = batch.to(device)

    with torch.no_grad():
        moisture_output, soil_output, lighting_output = model(batch)
        moisture_classifications = moisture_output.argmax(dim=1).cpu().numpy()
        soil_classifications = soil_output.argmax(dim=1).cpu().numpy()
        lighting_classifications = lighting_output.argmax(dim=1).cpu().numpy()

    return moisture_classifications, soil_classifications, lighting_classifications


"""
fields:
    Moisture: [0, 1, 2] -> 0 - "Sucha", 1 - "Normalna", 2 - "Wilgotna"
    Soil: [0, 1, 2] -> 0 - "Gliniasta", 1 - "Żyzna", 2 - "Piaszczysta"
    Lighting: [0, 1] -> 0 - "Słonecznie", 1 - "Pochmurnie"

vegetables:
    0 - pepper_ripe
    1 - pepper_unripe
    2 - pumpkin_ripe
    3 - tomato_ripe
    4 - tomato_unripe
"""
