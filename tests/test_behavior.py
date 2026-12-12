"""命令行为、搜索流程与异常路径测试（离线）"""

from ErisPulse import i18n
from support import FakeEvent, FakeResponse, sent_texts

LOLICON_URL = "https://api.lolicon.app/setu/v2"
MOSSIA_URL = "https://api.mossia.top/duckMo"
ANOSU_URL = "https://image.anosu.top/pixiv/json"


def _lolicon_payload(titles=("作品A",), url="https://img.example/100.jpg"):
    data = [
        {
            "pid": 100 + index,
            "title": title,
            "author": "作者A",
            "urls": {"original": url if index == 0 else f"https://img.example/{100 + index}.jpg"},
        }
        for index, title in enumerate(titles)
    ]
    return FakeResponse(payload={"error": "", "data": data})


def _mossia_payload():
    return FakeResponse(
        payload={
            "success": True,
            "data": [
                {
                    "pid": 123,
                    "title": "M",
                    "author": "作者M",
                    "urlsList": [{"urlSize": "original", "url": "https://img.example/m.jpg"}],
                }
            ],
        }
    )


def _sent_methods(event):
    return [method for method, _ in event.sent]


async def test_random_image_prefers_html(make_module):
    module = make_module()
    module.sdk.client.add("GET", LOLICON_URL, _lolicon_payload())
    event = FakeEvent(supported=("Text", "Html"))

    await module._handle_random_image(event)

    assert "Html" in _sent_methods(event)
    html = [content for method, content in event.sent if method == "Html"][0]
    assert "https://img.example/100.jpg" in html


async def test_random_image_falls_back_to_plain_link(make_module):
    module = make_module()
    module.sdk.client.add("GET", LOLICON_URL, _lolicon_payload())
    event = FakeEvent(supported=("Text",))

    await module._handle_random_image(event)

    assert i18n.t("SeTu.msg.image_link", url="https://img.example/100.jpg") in sent_texts(event)


async def test_random_image_downloads_for_image_only_platform(make_module):
    module = make_module()
    module.sdk.client.add("GET", LOLICON_URL, _lolicon_payload())
    module.sdk.client.add("GET", "https://img.example/100.jpg", FakeResponse(content=b"PNGDATA"))
    event = FakeEvent(supported=("Text", "Image"))

    await module._handle_random_image(event)

    assert ("Image", b"PNGDATA") in event.sent


async def test_random_image_gives_up_after_max_retries(make_module):
    module = make_module({"max_retries": 2})
    module.sdk.client.add("GET", LOLICON_URL, FakeResponse(status=500))
    event = FakeEvent()

    await module._handle_random_image(event)

    assert i18n.t("SeTu.msg.random_failed") in sent_texts(event)
    assert len(module.sdk.client.calls) == 2


async def test_status_panel_lists_sources(make_module):
    module = make_module()

    status = await module.get_status()

    assert status["current_api"] == "lolicon"
    assert set(status["apis"]) == {"lolicon", "mossia", "anosu"}

    event = FakeEvent()
    await module._handle_status_panel(event)
    text = sent_texts(event)
    assert i18n.t("SeTu.msg.status_title") in text
    assert "lolicon" in text


async def test_invalid_configured_api_falls_back(make_module):
    module = make_module({"current_api": "unknown-source"})

    assert module._current_source().name == "lolicon"
    assert (await module.get_status())["current_api"] == "lolicon"


async def test_switch_api_without_name_shows_usage(make_module):
    module = make_module()
    event = FakeEvent()

    await module._handle_switch_api(event, "")

    text = sent_texts(event)
    assert "lolicon" in text and "anosu" in text


async def test_switch_api_rejects_unknown_name(make_module, fake_sdk):
    module = make_module()
    event = FakeEvent()

    await module._handle_switch_api(event, "nope")

    assert not fake_sdk.config.writes
    assert i18n.t("SeTu.msg.switch_invalid", available="lolicon, mossia, anosu") in sent_texts(event)


async def test_switch_api_persists_choice(make_module, fake_sdk):
    module = make_module()
    event = FakeEvent()

    await module._handle_switch_api(event, "anosu")

    assert fake_sdk.config.writes == [("SeTu.current_api", "anosu")]
    assert i18n.t("SeTu.msg.switch_done", api="anosu") in sent_texts(event)


async def test_switch_api_write_failure_is_reported(make_module, fake_sdk):
    module = make_module()
    event = FakeEvent()

    def broken_set_config(key, value, immediate=False):
        raise RuntimeError("disk full")

    fake_sdk.config.setConfig = broken_set_config

    await module._handle_switch_api(event, "anosu")

    assert i18n.t("SeTu.msg.process_failed", error="anosu") in sent_texts(event)


async def test_search_full_flow_sends_selected_images(make_module):
    module = make_module({"r18_pass": True})
    module.sdk.client.add("GET", LOLICON_URL, _lolicon_payload(("作品A", "作品B")))
    event = FakeEvent(replies=["1", "初音 泳装", "是", "2", "1 2"], supported=("Text", "Html"))

    await module._handle_search(event)

    text = sent_texts(event)
    assert i18n.t("SeTu.msg.search_results_header") in text
    html_sent = [content for method, content in event.sent if method == "Html"]
    assert len(html_sent) == 2
    query = module.sdk.client.calls[0][2]["params"]
    assert query["r18"] == 1
    assert query["tag"] == ["初音", "泳装"]


async def test_search_r18_denied_when_disabled(make_module):
    module = make_module()
    module.sdk.client.add("GET", LOLICON_URL, _lolicon_payload())
    event = FakeEvent(replies=["1", "初音", "是", "1", "1"])

    await module._handle_search(event)

    assert i18n.t("SeTu.msg.search_r18_denied") in sent_texts(event)
    assert module.sdk.client.calls[0][2]["params"]["r18"] == 0


async def test_search_pid_skips_r18_question(make_module):
    module = make_module({"current_api": "mossia"})
    module.sdk.client.add("POST", MOSSIA_URL, _mossia_payload())
    event = FakeEvent(replies=["2", "123 456", "1", "1"])

    await module._handle_search(event)

    assert len(event.waits) == 4
    post_json = module.sdk.client.calls[0][2]["json"]
    assert post_json["pid"] == [123, 456]


async def test_search_rejects_duplicate_session(make_module):
    module = make_module()
    event = FakeEvent()
    module._active_searches.add(event.get_session_id())

    await module._handle_search(event)

    assert i18n.t("SeTu.msg.search_in_progress") in sent_texts(event)
    assert not event.waits


async def test_search_timeout_reports_and_releases_state(make_module):
    module = make_module()
    event = FakeEvent(replies=[])

    await module._handle_search(event)

    assert i18n.t("SeTu.msg.search_timeout") in sent_texts(event)
    assert event.get_session_id() not in module._active_searches


async def test_search_invalid_choice_reprompts(make_module):
    module = make_module()
    module.sdk.client.add("GET", LOLICON_URL, _lolicon_payload())
    event = FakeEvent(replies=["9", "1", "初音", "否", "1", "1"], supported=("Text", "Html"))

    await module._handle_search(event)

    assert i18n.t("SeTu.msg.search_invalid_option") in sent_texts(event)
    assert [content for method, content in event.sent if method == "Html"]


async def test_search_too_many_tags_reprompts(make_module):
    module = make_module()
    module.sdk.client.add("GET", LOLICON_URL, _lolicon_payload())
    event = FakeEvent(replies=["1", "a b c d", "初音", "否", "1", "1"])

    await module._handle_search(event)

    assert i18n.t("SeTu.msg.search_invalid_tag_count", max=3) in sent_texts(event)


async def test_search_num_out_of_range_reprompts(make_module):
    module = make_module()
    module.sdk.client.add("GET", LOLICON_URL, _lolicon_payload())
    event = FakeEvent(replies=["1", "初音", "否", "0", "21", "1", "1"])

    await module._handle_search(event)

    assert i18n.t("SeTu.msg.search_invalid_num_range", min=1, max=20) in sent_texts(event)


async def test_search_no_results(make_module):
    module = make_module()
    module.sdk.client.add("GET", LOLICON_URL, FakeResponse(payload={"error": "", "data": []}))
    event = FakeEvent(replies=["1", "初音", "否", "1"])

    await module._handle_search(event)

    assert i18n.t("SeTu.msg.search_no_results") in sent_texts(event)


async def test_search_network_failure_reports_no_results(make_module):
    module = make_module()
    module.sdk.client.add("GET", LOLICON_URL, RuntimeError("boom"))
    event = FakeEvent(replies=["1", "初音", "否", "1"])

    await module._handle_search(event)

    assert i18n.t("SeTu.msg.search_no_results") in sent_texts(event)


async def test_search_selection_without_valid_index(make_module):
    module = make_module()
    module.sdk.client.add("GET", LOLICON_URL, _lolicon_payload())
    event = FakeEvent(replies=["1", "初音", "否", "1", "9 0"])

    await module._handle_search(event)

    assert i18n.t("SeTu.msg.search_select_invalid") in sent_texts(event)


async def test_anosu_search_normalizes_results(make_module):
    module = make_module({"current_api": "anosu"})
    module.sdk.client.add(
        "GET",
        ANOSU_URL,
        FakeResponse(payload=[{"pid": 7, "title": "", "author": "", "url": "https://img.example/7.jpg"}]),
    )

    results = await module._search_images({"num": 1, "r18": 0, "tag": ["初音"]})

    assert results and results[0]["url"] == "https://img.example/7.jpg"
    assert results[0]["title"] == i18n.t("SeTu.msg.untitled")
    assert results[0]["author"] == i18n.t("SeTu.msg.unknown_author")
