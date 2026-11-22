import uuid

from bridge import MessageHistory, Session


def sample(message_id="m1", status="sent"):
    return {
        "messageId": message_id,
        "revision": 2,
        "conversationId": "global",
        "senderId": "alice",
        "recipientId": None,
        "text": "hello",
        "createdAt": "2026-11-22T00:00:00+00:00",
        "status": status,
        "error": None,
    }


def test_history_is_shared_per_user_and_updates_existing_message():
    history = MessageHistory(max_messages=3)
    history.remember("bob", sample(status="sending"))
    history.remember("bob", sample(status="sent"))
    history.remember("alice", sample())

    assert len(history.get("bob")) == 1
    assert history.get("bob")[0]["status"] == "sent"
    assert history.get("alice")[0]["messageId"] == "m1"


def test_history_is_bounded():
    history = MessageHistory(max_messages=2)
    history.remember("bob", sample("m1"))
    history.remember("bob", sample("m2"))
    history.remember("bob", sample("m3"))
    assert [item["messageId"] for item in history.get("bob")] == ["m2", "m3"]


def test_new_session_replays_previous_messages_and_unknown_sender():
    history = MessageHistory()
    history.remember("bob", sample(status="sent"))
    session = Session(str(uuid.uuid4()), history_store=history)
    session.username = "bob"
    session.connected = True
    with session.condition:
        session.connection("connected")
        session.replay_history()

    events = session.poll(0)["events"]
    assert any(event["type"] == "users.snapshot" and
               any(user["userId"] == "alice" for user in event["data"]["users"])
               for event in events)
    restored = [event["data"] for event in events if event["type"] == "message.upsert"]
    assert len(restored) == 1
    assert restored[0]["text"] == "hello"
    assert restored[0]["status"] == "sent"
