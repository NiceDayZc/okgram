import unittest
from unittest.mock import Mock, call

from okgram.mixins.story import StoryMixin


class StoryViewersTest(unittest.TestCase):
    def test_reads_and_normalizes_paginated_viewers(self):
        client = StoryMixin()
        first_user = {"pk": "1", "username": "first"}
        second_user = {"pk": "2", "username": "second"}
        client.story_viewers_page = Mock(
            side_effect=[
                {
                    "viewers": [{"user": first_user, "has_liked": False}],
                    "next_max_id": "next-page",
                },
                {"viewers": [second_user], "next_max_id": ""},
            ]
        )

        self.assertEqual(client.story_viewers("123"), [first_user, second_user])
        self.assertEqual(
            client.story_viewers_page.call_args_list,
            [call("123", max_id=""), call("123", max_id="next-page")],
        )

    def test_falls_back_to_legacy_users_key(self):
        client = StoryMixin()
        legacy_user = {"pk": "1", "username": "legacy"}
        client.story_viewers_page = Mock(
            return_value={"users": [legacy_user], "next_max_id": ""}
        )

        self.assertEqual(client.story_viewers("123"), [legacy_user])


if __name__ == "__main__":
    unittest.main()
