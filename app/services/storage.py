"""Private gallery storage boundary. Keys are generated here, never supplied by clients."""

import logging
from pathlib import Path
from uuid import uuid4


logger = logging.getLogger(__name__)

MAX_IMAGE_BYTES = 5 * 1024 * 1024
IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


def detect_image_type(data: bytes) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


class LocalDiskStorage:
    def __init__(self, root: Path):
        self.root = root

    @staticmethod
    def _check_key(key: str) -> str:
        stem, dot, extension = key.partition(".")
        if not dot or extension not in {"jpg", "png", "webp"} or len(stem) != 32:
            raise ValueError("Invalid gallery storage key")
        try:
            int(stem, 16)
        except ValueError as exc:
            raise ValueError("Invalid gallery storage key") from exc
        return key

    def save(self, data: bytes, content_type: str) -> str:
        extension = IMAGE_TYPES[content_type]
        self.root.mkdir(parents=True, exist_ok=True)
        while True:
            key = f"{uuid4().hex}{extension}"
            try:
                with (self.root / key).open("xb") as output:
                    output.write(data)
                return key
            except FileExistsError:
                continue
            except Exception:
                (self.root / key).unlink(missing_ok=True)
                raise

    def path(self, key: str) -> Path:
        return self.root / self._check_key(key)

    def delete(self, key: str) -> None:
        """Best effort: the database row is already gone, so a leftover file must not fail the request."""
        path = self.path(key)
        try:
            path.unlink(missing_ok=True)
        except OSError:
            logger.warning("Could not delete gallery file %s", key)
