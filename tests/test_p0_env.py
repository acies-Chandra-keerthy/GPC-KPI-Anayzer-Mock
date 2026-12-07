"""Phase 0: Neon connects and the Pub/Sub emulator makes a round trip."""
import time

import pytest

from common.config import settings
from common.db import connect


def test_neon_owner_connects():
    assert settings().neon_owner_url, "NEON_OWNER_URL missing in .env"
    with connect("owner") as c:
        assert c.execute("SELECT 1 AS one").fetchone()["one"] == 1


def test_emulator_roundtrip():
    s = settings()
    assert s.pubsub_emulator_host, "PUBSUB_EMULATOR_HOST missing in .env (refusing to touch real Pub/Sub)"
    from google.api_core.exceptions import AlreadyExists, NotFound
    from google.cloud import pubsub_v1

    pub, sub = pubsub_v1.PublisherClient(), pubsub_v1.SubscriberClient()
    topic = pub.topic_path(s.pubsub_project_id, "p0-test")
    subscription = sub.subscription_path(s.pubsub_project_id, "p0-test")

    # Fresh subscription each run so leftover messages from earlier runs can't satisfy the test.
    try:
        sub.delete_subscription(request={"subscription": subscription})
    except NotFound:
        pass
    try:
        pub.create_topic(name=topic)
    except AlreadyExists:
        pass
    sub.create_subscription(request={"name": subscription, "topic": topic})

    pub.publish(topic, b"ping").result(timeout=10)

    got, deadline = None, time.monotonic() + 5
    while got is None and time.monotonic() < deadline:
        resp = sub.pull(request={"subscription": subscription, "max_messages": 1}, timeout=5)
        for m in resp.received_messages:
            got = m.message.data
            sub.acknowledge(request={"subscription": subscription, "ack_ids": [m.ack_id]})
    assert got == b"ping"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q"]))
