import os

from flask import Flask

from campus import db


def create_app():
    # 包結構下 Flask(__name__) 缺省 static_folder 指向 campus/static（不存在）；
    # 顯式指向項目根 static/，維持模板 /static/... 引用不變（Issue#4）
    app = Flask(
        __name__,
        static_folder=os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static"
        ),
        static_url_path="/static",
    )
    # SECRET_KEY 讀環境變量；開發缺省值僅限本地，staging/上線必須配置
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-secret-change-me")

    from campus.front.routes import bp as front_bp
    from campus.admin.routes import bp as admin_bp

    app.register_blueprint(front_bp)
    app.register_blueprint(admin_bp)

    db.init_db()
    return app