import os
import sqlite3

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.db")

SCHOOLS = ["澳門大學", "澳門理工大學", "澳門旅遊大學", "澳門城市大學"]
CATEGORIES = ["學術講座", "文藝演出", "體育賽事", "就業招聘", "社團活動"]

# (school,title,date,category,location,desc,status,image,organizer,contact,capacity,registered,fee,deadline,tags,agenda,longdesc)
SEED = [
    ("澳門大學", "人工智能與社會講座", "2026-01-10", "學術講座", "澳大禮賓館", "探討 AI 對社會的影響。", "published", "lecture",
     "澳門大學計算機科學系", "cs@um.edu.mo", 200, 156, "免費", "2026-01-08", "AI|社會|倫理",
     "14:00 簽到|14:30 主題演講|15:30 圓桌討論|16:30 Q&A",
     "本講座邀請計算機科學系教授與社會學者對談，探討人工智能在就業、隱私與公共治理帶來的機遇與挑戰。\n內容涵蓋機器學習基礎、算法偏見、以及澳門在智慧城市建設中的 AI 應用案例。\n適合對科技與社會議題感興趣的師生與公眾參加，設現場問答環節。"),
    ("澳門理工大學", "校園歌手大賽", "2026-01-15", "文藝演出", "理工體育館", "年度校園歌手選拔。", "published", "concert",
     "澳門理工大學學生會", "su@mpu.edu.mo", 500, 412, "MOP 20", "2026-01-12", "音樂|比賽|校園",
     "18:30 入場|19:00 初賽表演|20:30 評審點評|21:00 頒獎",
     "年度校園歌手大賽匯聚各院系歌唱好手，經初賽選拔後於體育館舉行決賽。\n設專業音響與燈光舞台，邀請音樂人擔任評審，觀眾可現場投票支持喜愛歌手。\n優勝者將代表學校參加校際音樂交流活動。"),
    ("澳門旅遊大學", "旅遊業就業博覽", "2026-01-18", "就業招聘", "旅大展覽廳", "旅遊酒店業招聘對接。", "published", "career",
     "澳門旅遊大學就業中心", "career@utm.edu.mo", 300, 268, "免費", "2026-01-15", "就業|旅遊|酒店",
     "10:00 開幕|10:30 企業展位對接|13:00 履歷工作坊|15:00 模擬面試",
     "博覽邀請本地酒店、旅行社與會展企業設展位，提供實習與全職職位對接。\n設履歷診斷與模擬面試工作坊，協助學生提升求職技巧。\n參展企業涵蓋旅遊、酒店、會展與文創等範疇。"),
    ("澳門城市大學", "籃球友誼賽", "2026-01-20", "體育賽事", "城大體育館", "校際籃球友誼賽。", "published", "sports",
     "澳門城市大學體育部", "sport@cityu.edu.mo", 400, 305, "MOP 10", "2026-01-18", "籃球|校際|友誼",
     "15:00 熱身|15:30 上半場|16:30 中場表演|17:00 下半場|18:00 頒獎",
     "校際籃球友誼賽由城大主場迎戰友校代表隊，設男子組與女子組賽事。\n中場設啦啦隊與觀眾互動環節，歡迎師生入場支持。\n賽事採國際籃聯規則，設專業裁判與計時系統。"),
    ("澳門大學", "機器人工作坊", "2026-01-22", "社團活動", "澳大實驗樓", "動手組裝入門機器人。", "published", "robotics",
     "澳大機器人社", "robotics@um.edu.mo", 40, 38, "MOP 50", "2026-01-19", "機器人|動手|STEM",
     "14:00 講解原理|14:30 分組組裝|16:00 編程調試|17:00 成果展示",
     "工作坊帶領參加者從零組裝一台入門級機械臂，學習伺服馬達控制與基礎編程。\n名額有限，採小組制，每組獲配一套零件與工具。\n完成後可參加社內機器人競賽選拔。"),
    ("澳門理工大學", "設計思維講座", "2026-01-25", "學術講座", "理工演講廳", "設計思維方法論。", "published", "design",
     "澳門理工大學設計學院", "design@mpu.edu.mo", 120, 87, "免費", "2026-01-23", "設計|創新|方法論",
     "14:00 方法論講解|15:00 案例拆解|15:45 小組練習|16:30 分享",
     "講座介紹設計思維五階段（同理、定義、發想、原型、測試），並以本地產品案例拆解。\n設小組練習環節，參加者即場運用方法解決一個真實問題。\n適合設計、商科與工程背景師生。"),
    ("澳門旅遊大學", "廚藝展示日", "2026-01-28", "文藝演出", "旅大實習廚房", "學生廚藝成果展示。", "published", "culinary",
     "澳門旅遊大學廚藝學院", "culinary@utm.edu.mo", 80, 74, "MOP 30", "2026-01-25", "廚藝|展示|品嚐",
     "11:00 現場烹飪演示|12:00 成果品嚐|13:00 評審交流|14:00 頒獎",
     "廚藝展示日由實習廚房學生現場烹調拿手菜式，涵蓋中葡fusion與本地特色菜。\n設品嚐環節與評審交流，觀眾可近距離觀摩廚藝技巧。\n門票含品嚐份額，名額有限。"),
    ("澳門城市大學", "創業分享會", "2026-02-01", "就業招聘", "城大會議廳", "校友創業經驗分享。", "published", "startup",
     "澳門城市大學創業中心", "startup@cityu.edu.mo", 100, 61, "免費", "2026-01-29", "創業|校友|分享",
     "14:00 校友分享|15:00 圓桌對談|16:00 項目對接|17:00 自由交流",
     "分享會邀請三位創業校友講述從校園項目到公司營運的歷程，涵蓋融資、團隊與市場驗證。\n設項目對接環節，在校團隊可與校友導師配對。\n歡迎有創業意向的師生參加。"),
    ("澳門大學", "馬拉松訓練營", "2026-02-05", "體育賽事", "澳大運動場", "備戰校園馬拉松。", "published", "marathon",
     "澳大體育事務部", "sport@um.edu.mo", 60, 52, "MOP 20", "2026-02-02", "跑步|訓練|馬拉松",
     "07:00 熱身|07:30 分組訓練|09:00 技術講解|09:30 放鬆拉伸",
     "訓練營由專業教練帶領，備戰校園馬拉松，涵蓋配速、耐力與跑姿技術。\n按程度分組訓練，設體能評估與個別建議。\n適合初跑者與進階跑者。"),
]

COLS = ("school,title,date,category,location,desc,status,image,organizer,contact,"
        "capacity,registered,fee,deadline,tags,agenda,longdesc")


def _conn():
    return sqlite3.connect(DB)


def init_db():
    with _conn() as c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS activities ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, school TEXT, title TEXT, date TEXT, "
            "category TEXT, location TEXT, desc TEXT, status TEXT, image TEXT, organizer TEXT, "
            "contact TEXT, capacity INTEGER, registered INTEGER, fee TEXT, deadline TEXT, "
            "tags TEXT, agenda TEXT, longdesc TEXT)"
        )
        if c.execute("SELECT COUNT(*) FROM activities").fetchone()[0] == 0:
            c.executemany(f"INSERT INTO activities ({COLS}) VALUES ({','.join('?'*17)})", SEED)


def query_activities(q=None, school=None, category=None):
    sql = ("SELECT id,school,title,date,category,location,desc,image FROM activities "
           "WHERE status='published'")
    args = []
    if q:
        sql += " AND (title LIKE ? OR desc LIKE ?)"
        args += [f"%{q}%", f"%{q}%"]
    if school:
        sql += " AND school=?"
        args.append(school)
    if category:
        sql += " AND category=?"
        args.append(category)
    sql += " ORDER BY date DESC, id DESC"
    with _conn() as c:
        return c.execute(sql, args).fetchall()


def get_activity(aid):
    with _conn() as c:
        return c.execute(
            "SELECT id,school,title,date,category,location,desc,status,image,organizer,contact,"
            "capacity,registered,fee,deadline,tags,agenda,longdesc "
            "FROM activities WHERE id=? AND status='published'", (aid,)
        ).fetchone()