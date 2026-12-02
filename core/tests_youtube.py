"""Tests for the feed-driven YouTube section on the home page.

Nothing here touches the network: the parser is fed a small sample of the real
Atom feed and the fetch step is patched.
"""
from unittest import mock

from django.core.cache import cache
from django.test import TestCase, override_settings

from core import youtube

SAMPLE_FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:media="http://search.yahoo.com/mrss/"
      xmlns:yt="http://www.youtube.com/xml/schemas/2015">
  <title>Techno Mate Technologies</title>
  <entry>
    <id>yt:video:czsB7jNuVWY</id>
    <yt:videoId>czsB7jNuVWY</yt:videoId>
    <title>Mr. Edric Shee of Faci Group Singapore visited us.</title>
    <link rel="alternate" href="https://www.youtube.com/watch?v=czsB7jNuVWY"/>
    <published>2026-09-02T06:12:00+00:00</published>
    <media:group>
      <media:thumbnail url="https://i4.ytimg.com/vi/czsB7jNuVWY/hqdefault.jpg" width="480" height="360"/>
    </media:group>
  </entry>
  <entry>
    <id>yt:video:43u7RPeFetY</id>
    <yt:videoId>43u7RPeFetY</yt:videoId>
    <title>Xieli Pharmaceutical visit Daffodil Office</title>
    <link rel="alternate" href="https://www.youtube.com/watch?v=43u7RPeFetY"/>
    <published>2026-08-12T05:00:00+00:00</published>
  </entry>
</feed>
"""


class ParseFeedTests(TestCase):
    def test_reads_id_title_link_and_thumbnail(self):
        videos = youtube.parse_feed(SAMPLE_FEED)

        self.assertEqual(len(videos), 2)
        first = videos[0]
        self.assertEqual(first["id"], "czsB7jNuVWY")
        self.assertEqual(first["title"], "Mr. Edric Shee of Faci Group Singapore visited us.")
        self.assertEqual(first["url"], "https://www.youtube.com/watch?v=czsB7jNuVWY")
        self.assertEqual(first["thumbnail"], "https://i4.ytimg.com/vi/czsB7jNuVWY/hqdefault.jpg")
        self.assertEqual(first["published"].year, 2026)

    def test_falls_back_to_a_predictable_thumbnail(self):
        videos = youtube.parse_feed(SAMPLE_FEED)

        self.assertEqual(videos[1]["thumbnail"], "https://i.ytimg.com/vi/43u7RPeFetY/hqdefault.jpg")

    def test_honours_the_limit(self):
        self.assertEqual(len(youtube.parse_feed(SAMPLE_FEED, limit=1)), 1)


@override_settings(YOUTUBE_CHANNEL_ID="UCRpi3pC7Y-B8sl2sTxW9wXw")
class LatestVideosTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_fetches_once_and_then_serves_from_cache(self):
        with mock.patch.object(
            youtube, "fetch_feed", return_value=SAMPLE_FEED.encode()
        ) as fetch:
            first = youtube.latest_videos(2)
            second = youtube.latest_videos(2)

        self.assertEqual(len(first), 2)
        self.assertEqual(first, second)
        self.assertEqual(fetch.call_count, 1)

    def test_returns_nothing_when_the_feed_fails(self):
        with mock.patch.object(youtube, "fetch_feed", side_effect=OSError("no network")):
            with self.assertLogs("core.youtube", level="WARNING"):
                self.assertEqual(youtube.latest_videos(3), [])

        # The empty result is cached briefly so a broken feed is not retried on
        # every request.
        self.assertIsNotNone(
            cache.get(youtube.CACHE_KEY.format(channel_id=youtube.channel_id(), limit=3))
        )

    @override_settings(YOUTUBE_CHANNEL_ID="")
    def test_disabled_channel_skips_the_network(self):
        with mock.patch.object(youtube, "fetch_feed") as fetch:
            self.assertEqual(youtube.latest_videos(3), [])
        fetch.assert_not_called()


class HomeYouTubeSectionTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_section_lists_the_latest_uploads(self):
        feed = youtube.parse_feed(SAMPLE_FEED.encode(), limit=2)
        with mock.patch("core.youtube.latest_videos", return_value=feed):
            response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn("Our latest videos", body)
        self.assertIn('data-youtube-id="czsB7jNuVWY"', body)
        self.assertIn("Mr. Edric Shee of Faci Group Singapore visited us.", body)

    def test_section_is_left_out_when_the_feed_is_down(self):
        with mock.patch("core.youtube.latest_videos", return_value=[]):
            response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Our latest videos", response.content.decode())
