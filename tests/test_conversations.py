from app.conversations import ConversationStore


def test_conversation_history_is_bounded():
    store = ConversationStore(max_messages=4)
    key, history = store.get_or_create()
    assert history == []
    for index in range(4):
        store.append(key, f"question {index}", f"answer {index}")
    _, history = store.get_or_create(key)
    assert len(history) == 4
    assert history[0]["content"] == "question 2"


def test_conversation_can_be_cleared():
    store = ConversationStore()
    key, _ = store.get_or_create()
    store.append(key, "hello", "hi")
    assert store.clear(key) is True
    assert store.clear(key) is False
    _, history = store.get_or_create(key)
    assert history == []


def test_store_limits_number_of_conversations():
    store = ConversationStore(max_conversations=2)
    first, _ = store.get_or_create("first")
    store.append(first, "one", "one")
    store.get_or_create("second")
    store.get_or_create("third")
    assert store.count() == 2
    _, history = store.get_or_create("first")
    assert history == []
