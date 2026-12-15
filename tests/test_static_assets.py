"""Issue#4（BUG-02）回歸：靜態資源必須經 /static 正常服務。

根因：包結構重構後 Flask(__name__) 的 static_folder 缺省指向 campus/static
（不存在），頂層 static/ 未被服務。本文件鎖定對外行為與根因消除條件。
"""
import os

import app as appmod


def test_static_image_served(client):
    resp = client.get("/static/img/hero.jpg")
    assert resp.status_code == 200
    assert len(resp.data) > 0


def test_static_css_served(client):
    resp = client.get("/static/css/site.css")
    assert resp.status_code == 200


def test_static_js_served(client):
    resp = client.get("/static/js/app.js")
    assert resp.status_code == 200


def test_static_missing_returns_404(client):
    resp = client.get("/static/img/not-exist.jpg")
    assert resp.status_code == 404


def test_static_folder_points_to_project_root():
    """根因消除：static_folder 必須指向項目根 static/ 且目錄存在。"""
    # app.py 位於項目根，dirname 一層即項目根
    expected = os.path.join(os.path.dirname(os.path.abspath(appmod.__file__)), "static")
    assert os.path.normcase(os.path.abspath(appmod.app.static_folder)) == os.path.normcase(expected)
    assert os.path.isdir(appmod.app.static_folder)