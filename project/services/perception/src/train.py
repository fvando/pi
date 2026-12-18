"""Trains the driver-risk CNN via transfer learning on MobileNetV2 and
registers the resulting model in MLflow. Run offline (not part of the API's
request path): `python -m src.train --data-dir /app/data/train`.

Expects data-dir organized as one subfolder per class, matching
model.RISK_CLASSES (e.g. normal/, distraído/, sonolento/), as in the
State Farm Distracted Driver Detection dataset layout.
"""
import argparse
import logging
import os

import mlflow
import mlflow.pytorch
import torch
from torch import nn, optim
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, models, transforms

from .model import RISK_CLASSES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("perception.train")

MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")
MODEL_PATH = os.getenv("MODEL_PATH", "/app/data/model.pt")


def build_model(num_classes: int) -> nn.Module:
    model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)
    for param in model.features.parameters():
        param.requires_grad = False
    model.classifier[1] = nn.Linear(model.last_channel, num_classes)
    return model


def train(data_dir: str, epochs: int, batch_size: int, lr: float) -> None:
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    dataset = datasets.ImageFolder(data_dir, transform=transform)
    if dataset.classes != RISK_CLASSES:
        logger.warning(
            "Dataset classes %s do not match expected RISK_CLASSES %s; "
            "class indices will follow the dataset's own ordering.",
            dataset.classes, RISK_CLASSES,
        )

    val_size = max(1, int(0.2 * len(dataset)))
    train_size = len(dataset) - val_size
    train_set, val_set = random_split(dataset, [train_size, val_size])

    train_loader = DataLoader(train_set, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_set, batch_size=batch_size)

    model = build_model(num_classes=len(dataset.classes))
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.classifier.parameters(), lr=lr)

    mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
    mlflow.set_experiment("driver-risk-classifier")

    with mlflow.start_run():
        mlflow.log_params({"epochs": epochs, "batch_size": batch_size, "lr": lr, "classes": dataset.classes})

        for epoch in range(epochs):
            model.train()
            running_loss = 0.0
            for images, labels in train_loader:
                images, labels = images.to(device), labels.to(device)
                optimizer.zero_grad()
                outputs = model(images)
                loss = criterion(outputs, labels)
                loss.backward()
                optimizer.step()
                running_loss += loss.item() * images.size(0)

            train_loss = running_loss / len(train_set)

            model.eval()
            correct = 0
            with torch.no_grad():
                for images, labels in val_loader:
                    images, labels = images.to(device), labels.to(device)
                    outputs = model(images)
                    correct += (outputs.argmax(dim=1) == labels).sum().item()
            val_accuracy = correct / len(val_set)

            logger.info("epoch=%d train_loss=%.4f val_accuracy=%.4f", epoch + 1, train_loss, val_accuracy)
            mlflow.log_metrics({"train_loss": train_loss, "val_accuracy": val_accuracy}, step=epoch)

        mlflow.pytorch.log_model(model, artifact_path="model", registered_model_name="driver-risk-classifier")

        scripted = torch.jit.script(model.cpu())
        scripted.save(MODEL_PATH)
        mlflow.log_artifact(MODEL_PATH)
        logger.info("Saved TorchScript model to %s and registered run in MLflow", MODEL_PATH)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    args = parser.parse_args()
    train(args.data_dir, args.epochs, args.batch_size, args.lr)
