"""Module de traitement des images de signatures"""
import cv2
import numpy as np
import os

try:
    from tensorflow.keras.applications.resnet50 import preprocess_input
except ImportError:
    try:
        from keras.applications.resnet50 import preprocess_input
    except ImportError:
        def preprocess_input(x):
            x = x.astype(np.float32)
            mean = np.array([103.939, 116.779, 123.68], dtype=np.float32)
            x = x[..., ::-1]
            x -= mean
            return x

class ImagePreprocessor:
    def __init__(self, img_size=(224, 224)):
        self.img_size = img_size

    def load_image(self, image_path):
        try:
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                print(f"[ERROR] cv2.imread returned None for: {image_path}")
                return None
            return img
        except Exception as e:
            print(f"Erreur chargement image: {e}")
            return None

    def _crop_signature(self, img, pad=20):
        coords = cv2.findNonZero(img)
        if coords is None:
            return img
        x, y, w, h = cv2.boundingRect(coords)
        x1 = max(0, x - pad)
        y1 = max(0, y - pad)
        x2 = min(img.shape[1], x + w + pad)
        y2 = min(img.shape[0], y + h + pad)
        return img[y1:y2, x1:x2]

    def _resize_and_center(self, img):
        target_w, target_h = self.img_size
        h, w = img.shape
        if h == 0 or w == 0:
            return np.zeros((target_h, target_w), dtype=np.uint8)
        scale = min(target_w / w, target_h / h)
        new_w = max(1, int(w * scale))
        new_h = max(1, int(h * scale))
        resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
        canvas = np.zeros((target_h, target_w), dtype=np.uint8)
        x_off = (target_w - new_w) // 2
        y_off = (target_h - new_h) // 2
        canvas[y_off:y_off + new_h, x_off:x_off + new_w] = resized
        return canvas

    def preprocess(self, image):
        try:
            print(f"[DEBUG] preprocess called")
            if isinstance(image, str):
                img = self.load_image(image)
                if img is None:
                    return None
            else:
                img = image.copy()
                if len(img.shape) == 3:
                    img = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
            _, img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            img = 255 - img
            img = self._crop_signature(img, pad=20)
            img = self._resize_and_center(img)
            rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB).astype(np.float32)
            rgb = preprocess_input(rgb)
            print(f"[DEBUG] preprocess OK, shape={rgb.shape}")
            return rgb.astype(np.float32)
        except Exception as e:
            print(f"[ERROR] preprocess failed: {e}")
            import traceback
            traceback.print_exc()
            return None

    def batch_preprocess(self, images):
        batch = []
        for img in images:
            processed = self.preprocess(img)
            if processed is not None:
                batch.append(processed)
        return np.array(batch, dtype=np.float32) if batch else None

    def save_processed_image(self, image, output_path):
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            img = image.copy()
            mean = np.array([103.939, 116.779, 123.68], dtype=np.float32)
            img = img + mean
            img = np.clip(img, 0, 255).astype(np.uint8)
            if len(img.shape) == 3 and img.shape[2] == 3:
                img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
            cv2.imwrite(output_path, img)
            return True
        except Exception as e:
            print(f"Erreur sauvegarde image: {e}")
            return False

    def enhance_contrast(self, image):
        if image.dtype in [np.float32, np.float64]:
            image = np.clip(image, 0, 255).astype(np.uint8)
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(image)
        return enhanced.astype('float32') / 255.0