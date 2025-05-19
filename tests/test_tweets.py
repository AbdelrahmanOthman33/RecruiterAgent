import json
import os
import tempfile
import types
import unittest
from unittest.mock import patch

import sys

# Provide a minimal 'requests' module so tools.x.tweets imports succeed
import tests.requests as requests_stub
exceptions = types.SimpleNamespace(
    HTTPError=Exception, ConnectionError=Exception, Timeout=Exception
)
requests_stub.exceptions = exceptions
sys.modules.setdefault("requests", requests_stub)
sys.modules.setdefault("requests.sessions", requests_stub.sessions)
sys.modules.setdefault("requests.exceptions", exceptions)

from tools.x import tweets

API_BASE = "https://api.twitter.com/2"

class TweetsTests(unittest.TestCase):
    def test_get_user_id_from_username(self):
        with patch.object(tweets, "make_request", return_value={"data": {"id": "123"}}) as m_req:
            self.assertEqual(tweets.get_user_id_from_username("testuser"), "123")
            m_req.assert_called()

    def test_get_user_profile(self):
        profile = {"id": "1", "name": "Name", "username": "testuser"}
        with patch.object(tweets, "make_request", return_value={"data": profile}) as m_req:
            data = tweets.get_user_profile("testuser")
            self.assertEqual(data["username"], "testuser")
            m_req.assert_called()

    def test_get_user_tweets_exclude_retweets(self):
        sample = {
            "data": [
                {"id": "1", "text": "tweet1"},
                {"id": "2", "text": "rt", "referenced_tweets": [{"type": "retweeted"}]},
            ]
        }
        with patch.object(tweets, "make_request", return_value=sample) as m_req:
            tweets_list = tweets.get_user_tweets("5", exclude_retweets=True)
            self.assertEqual(len(tweets_list), 1)
            self.assertEqual(tweets_list[0]["id"], "1")
            m_req.assert_called()

    def test_get_latest_tweet(self):
        with patch.object(tweets, "get_user_id_from_username", return_value="5") as m_uid, \
             patch.object(tweets, "get_user_tweets", return_value=[{"id": "7"}]):
            latest = tweets.get_latest_tweet("someone")
            m_uid.assert_called_with("someone")
            self.assertEqual(latest["id"], "7")

    def test_get_tweet_metrics(self):
        with patch.object(tweets, "get_tweet_by_id", return_value={"public_metrics": {"like_count": 1}}):
            metrics = tweets.get_tweet_metrics("10")
            self.assertEqual(metrics["like_count"], 1)

    def test_search_by_hashtag(self):
        with patch.object(tweets, "make_request", return_value={"data": [{"id": "1"}]}) as m_req:
            data = tweets.search_by_hashtag("test", max_results=1)
            self.assertEqual(data[0]["id"], "1")
            m_req.assert_called()

    def test_check_if_following(self):
        with patch.object(tweets, "get_user_id_from_username", side_effect=["1", "2"]), \
             patch.object(tweets, "get_user_following", return_value=[{"id": "2"}]):
            self.assertTrue(tweets.check_if_following("a", "b"))

    def test_extract_helpers_and_formatting(self):
        tweet = {
            "id": "1",
            "text": "Hello #a @b https://t.co/x",
            "created_at": "2024-01-01T00:00:00Z",
            "public_metrics": {"like_count": 2, "retweet_count": 3, "reply_count": 1},
            "entities": {
                "hashtags": [{"tag": "a"}],
                "mentions": [{"username": "b"}],
                "urls": [{"expanded_url": "https://x.com"}],
            },
        }
        self.assertEqual(tweets.extract_hashtags(tweet), ["a"])
        self.assertEqual(tweets.extract_mentions(tweet), ["b"])
        self.assertEqual(tweets.extract_urls(tweet), ["https://x.com"])
        fmt = tweets.format_tweet_for_display(tweet)
        self.assertIn("ID: 1", fmt)

        profile = {
            "id": "1",
            "username": "u",
            "name": "User",
            "created_at": "2024-01-01T00:00:00Z",
            "public_metrics": {"followers_count": 1, "following_count": 1, "tweet_count": 1},
        }
        fmt_p = tweets.format_user_profile_for_display(profile)
        self.assertIn("@u", fmt_p)

    def test_save_json_helpers(self):
        with patch.object(tweets, "get_user_profile", return_value={"id": "1"}), \
             patch.object(tweets, "get_user_id_from_username", return_value="1"), \
             patch.object(tweets, "get_user_tweets", return_value=[{"id": "2"}]):
            with tempfile.TemporaryDirectory() as td:
                prof_file = os.path.join(td, "p.json")
                tweet_file = os.path.join(td, "t.json")
                self.assertEqual(tweets.save_user_profile_to_json("u", prof_file), prof_file)
                self.assertTrue(os.path.exists(prof_file))
                self.assertEqual(tweets.save_user_tweets_to_json("u", 1, tweet_file), tweet_file)
                self.assertTrue(os.path.exists(tweet_file))

if __name__ == "__main__":
    unittest.main()