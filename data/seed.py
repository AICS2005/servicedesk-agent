import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import sqlite3
from app.db import init_db, DB_PATH

init_db()
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

assets = [
    ("D001", "笔记本电脑", "张三", "2028-12-31", "在用"),
    ("D002", "显示器", "李四", "2024-06-30", "在用"),
    ("D003", "打印机", "王五", "2028-03-31", "在用"),
    ("D004", "键盘", "赵六", "2028-01-15", "在用"),
]
cur.executemany("INSERT OR REPLACE INTO assets VALUES (?, ?, ?, ?, ?)", assets)
conn.commit()
conn.close()
print("seed done")