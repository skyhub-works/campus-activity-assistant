# 前台基線測試：fixtures（_db／client）由 tests/conftest.py 提供，斷言與重構前一致。


def test_index_renders(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "澳門校園活動助手" in r.get_data(as_text=True)


def test_search(client):
    r = client.get("/?q=歌手")
    text = r.get_data(as_text=True)
    assert "校園歌手大賽" in text
    assert "籃球友誼賽" not in text


def test_school_filter(client):
    r = client.get("/?school=澳門大學")
    text = r.get_data(as_text=True)
    assert "人工智能與社會講座" in text
    assert "校園歌手大賽" not in text


def test_detail_and_404(client):
    assert client.get("/activity/1").status_code == 200
    assert client.get("/activity/999").status_code == 404


# 註：收藏持久化尚無測試（種子缺陷未覆蓋），留 hotfix TDD 補紅→綠。