import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from okgram.mixins.upload import UploadMixin


class _Response:
    status_code = 200
    text = ""

    def json(self):
        return {"upload_id": "123"}


class _Session:
    def __init__(self):
        self.headers = None

    def post(self, url, *, data, headers, timeout):
        self.headers = headers
        return _Response()


class _Client(UploadMixin):
    VIDEO_CONFIGURE_DELAY = 0

    def __init__(self):
        self.base_headers = {}
        self.device = SimpleNamespace(uuid="uuid", device_id="device", profile={})
        self.last_json = {}
        self.request_timeout = 1
        self.session = _Session()
        self.user_id = "42"
        self.request_endpoint = None

    def private_request(self, endpoint, data):
        self.request_endpoint = endpoint
        return {"media": {"id": "media-id"}}


class StoryVideoUploadTest(unittest.TestCase):
    def setUp(self):
        self.client = _Client()
        temp = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        temp.write(b"video")
        temp.close()
        self.video_path = Path(temp.name)

    def tearDown(self):
        self.video_path.unlink()

    def _rupload_params(self, **kwargs):
        self.client.video_rupload(
            self.video_path,
            duration_ms=14_000,
            width=464,
            height=848,
            **kwargs,
        )
        return json.loads(
            self.client.session.headers["X-Instagram-Rupload-Params"]
        )

    def test_story_video_rupload_sets_story_product_type_params(self):
        params = self._rupload_params(to_story=True)

        self.assertEqual(params["extract_cover_frame"], "1")
        self.assertEqual(params["content_tags"], "has-overlay")
        self.assertEqual(params["for_album"], "1")

    def test_regular_video_rupload_does_not_set_story_params(self):
        params = self._rupload_params()

        self.assertNotIn("extract_cover_frame", params)
        self.assertNotIn("content_tags", params)
        self.assertNotIn("for_album", params)

    def test_album_video_keeps_sidecar_param_without_story_params(self):
        params = self._rupload_params(for_album=True)

        self.assertEqual(params["is_sidecar"], "1")
        self.assertNotIn("extract_cover_frame", params)
        self.assertNotIn("content_tags", params)
        self.assertNotIn("for_album", params)

    def test_video_story_uses_video_configure_endpoint(self):
        self.client.story_configure(
            "123", is_video=True, width=464, height=848, duration_ms=14_000
        )

        self.assertEqual(
            self.client.request_endpoint, "media/configure_to_story/?video=1"
        )

    def test_photo_story_keeps_photo_configure_endpoint(self):
        self.client.story_configure("123", width=464, height=848)

        self.assertEqual(self.client.request_endpoint, "media/configure_to_story/")

    def test_video_upload_to_story_requests_story_rupload(self):
        rupload_kwargs = {}

        def video_rupload(path, **kwargs):
            rupload_kwargs.update(kwargs)
            return "123", 464, 848, 14_000

        self.client.video_rupload = video_rupload
        self.client.video_upload_to_story(self.video_path)

        self.assertIs(rupload_kwargs["to_story"], True)


if __name__ == "__main__":
    unittest.main()
