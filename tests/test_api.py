import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

from bird_finder.errors import BirdAPIError
from bird_finder.api import upload_photo
from bird_finder.config import Settings


class UploadPhotoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.image_path = Path(self.temp_dir.name) / "bird.jpg"
        self.image_path.write_bytes(b"jpeg-data")
        self.settings = Settings(
            api_url="https://api.example.test",
            feeder_id="feeder 1",
            gpio_pin=23,
            capture_dir=Path(self.temp_dir.name),
        )

    @patch("requests.post")
    def test_posts_jpeg_in_file_field_and_returns_prediction(self, post) -> None:
        response = post.return_value
        response.status_code = 200
        response.json.return_value = {"visit_id": "visit-1", "predictions": []}

        result = upload_photo(self.settings, self.image_path)

        self.assertEqual(result["visit_id"], "visit-1")
        args, kwargs = post.call_args
        self.assertEqual(
            args[0],
            "https://api.example.test/api/v1/feeders/feeder%201/predict",
        )
        self.assertEqual(kwargs["files"]["file"][0], "bird.jpg")
        self.assertEqual(kwargs["files"]["file"][2], "image/jpeg")
        self.assertEqual(kwargs["timeout"], 30)

    @patch("requests.post")
    def test_reports_http_failure(self, post) -> None:
        post.return_value.status_code = 503

        with self.assertRaisesRegex(BirdAPIError, "HTTP 503"):
            upload_photo(self.settings, self.image_path)

        self.assertTrue(self.image_path.exists())

    @patch("requests.post")
    def test_rejects_images_over_api_size_limit(self, post) -> None:
        self.image_path.write_bytes(b"x" * 10_000_001)

        with self.assertRaisesRegex(BirdAPIError, "Image exceeds 10 MB"):
            upload_photo(self.settings, self.image_path)

        post.assert_not_called()
        self.assertTrue(self.image_path.exists())

    @patch("requests.post", side_effect=requests.Timeout)
    def test_reports_network_failure(self, _post) -> None:
        with self.assertRaisesRegex(BirdAPIError, "Failed to connect to Bird API"):
            upload_photo(self.settings, self.image_path)


if __name__ == "__main__":
    unittest.main()
