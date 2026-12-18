import hashlib
import logging
import os

logger = logging.getLogger("perception")

MODEL_PATH = os.getenv("MODEL_PATH", "/app/data/model.pt")

RISK_CLASSES = ["normal", "distraído", "sonolento"]

_model = None


def _load_model():
    """Lazily loads the trained CNN (MobileNetV2 transfer learning) if a
    checkpoint exists. Training happens offline via train.py and is tracked
    in MLflow; this service only serves inference."""
    global _model
    if _model is not None:
        return _model
    if not os.path.exists(MODEL_PATH):
        logger.warning("No trained model found at %s; using heuristic fallback", MODEL_PATH)
        _model = False
        return _model

    import torch

    _model = torch.jit.load(MODEL_PATH, map_location="cpu")
    _model.eval()
    logger.info("Loaded trained model from %s", MODEL_PATH)
    return _model


def _heuristic_score(image_bytes: bytes) -> tuple[float, str]:
    """Deterministic stand-in used only when no trained checkpoint is
    available yet (e.g. first run before training). Keeps the API usable
    end-to-end while the CNN is being trained/registered in MLflow."""
    digest = hashlib.sha256(image_bytes).digest()
    score = digest[0] / 255.0
    category = RISK_CLASSES[digest[1] % len(RISK_CLASSES)]
    return score, category


def predict_risk(image_bytes: bytes) -> tuple[float, str]:
    model = _load_model()
    if model is False:
        return _heuristic_score(image_bytes)

    import io

    import torch
    from PIL import Image
    from torchvision import transforms

    preprocess = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    tensor = preprocess(image).unsqueeze(0)

    with torch.no_grad():
        logits = model(tensor)
        probs = torch.softmax(logits, dim=1).squeeze(0)

    normal_idx = RISK_CLASSES.index("normal")
    risk_score = float(1.0 - probs[normal_idx])
    category = RISK_CLASSES[int(torch.argmax(probs))]
    return risk_score, category
