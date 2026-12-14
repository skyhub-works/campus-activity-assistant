import os

from flask import Flask

from campus import db


def create_app():
    app = Flask(__name__)
    # SECRET_KEY 讀環境變量；開發缺省值僅限本地，staging/上線必須配置
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-secret-change-me")

    from campus.front.routes import bp as front_bp
    from campus.admin.routes import bp as admin_bp

    app.register_blueprint(front_bp)
    app.register_blueprint(admin_bp)

    db.init_db()
    return app