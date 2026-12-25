"""只在本机运行的练习服务。仅使用虚构数据，不作为生产部署。"""
import argparse
import contextlib
import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sqlite3
import threading
import uuid

BASE = Path(__file__).resolve().parent


def read_config(path):
    cfg = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(cfg, dict) or set(cfg) != {"title", "version", "subject", "field", "rules"}:
        raise ValueError("仅支持 title、version、subject、field、rules 五个字段")
    def label(v):
        return isinstance(v, str) and 0 < len(v) <= 80 and v.strip() == v and v.isprintable()
    if not all(label(cfg[x]) for x in ("title", "version", "subject", "field")):
        raise ValueError("名称不能为空，最多80个可打印字符，首尾不要空格")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", cfg["version"]):
        raise ValueError("使用三段数字版本，如 1.0.0")
    rules = cfg["rules"]
    if not isinstance(rules, dict) or not 2 <= len(rules) <= 8:
        raise ValueError("rules 需要2至8个不同选项")
    for k, pair in rules.items():
        if not label(k) or not isinstance(pair, list) or len(pair) != 2 or not all(map(label, pair)):
            raise ValueError("每个选项都要给出结果和下一步")
    return cfg


def decide(cfg, value):
    return cfg["rules"].get(value) if isinstance(value, str) else None


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


@contextlib.contextmanager
def database():
    with contextlib.closing(sqlite3.connect(BASE / "tasks.sqlite3", timeout=5)) as db:
        db.row_factory = sqlite3.Row
        with db:
            yield db


def tick(cfg):
    with database() as db:
        db.execute("BEGIN IMMEDIATE")
        for row in db.execute("SELECT * FROM tasks WHERE state='pending' ORDER BY rowid LIMIT 50").fetchall():
            ans = decide(cfg, row["value"]) if row["version"] == cfg["version"] else None
            result, action = ans or ("处理失败", "恢复提交时的规则版本，核对输入后再提交")
            db.execute("""UPDATE tasks SET state=?,result=?,action=?,run=?,finished=?
                          WHERE id=? AND state='pending'""",
                       ("done" if ans else "failed", result, action, uuid.uuid4().hex, now(), row["id"]))


def worker(cfg, stop):
    while not stop.wait(2):
        try:
            tick(cfg)
        except sqlite3.Error as err:
            print(now(), "数据库暂不可用，下轮重试", type(err).__name__, flush=True)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_data(self, data, status=200, html=False):
        payload = data if html else json.dumps(data, ensure_ascii=True).encode()
        self.send_response(status)
        self.send_header("Content-Type", ("text/html" if html else "application/json") + "; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(payload)

    def allowed(self):
        host = "127.0.0.1:" + str(self.server.server_port)
        return self.headers.get("Host") == host and self.headers.get("Origin", "http://"+host) == "http://"+host

    def do_GET(self):
        if not self.allowed():
            return self.send_data("仅限本机同源", 403)
        if self.path == "/":
            return self.send_data((BASE / "index.html").read_bytes(), html=True)
        if self.path != "/api/records":
            return self.send_data("无此入口", 404)
        try:
            with database() as db:
                rows = [dict(r) for r in db.execute("SELECT * FROM tasks ORDER BY rowid DESC")]
            return self.send_data(rows)
        except sqlite3.Error:
            return self.send_data("读取失败，请检查服务和数据文件", 503)

    def do_POST(self):
        if not self.allowed():
            return self.send_data("仅限本机同源", 403)
        if self.path != "/api/records":
            return self.send_data("无此入口", 404)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 4096 or self.headers.get_content_type() != "application/json":
                raise ValueError
            item = json.loads(self.rfile.read(n))
            if not isinstance(item, dict) or set(item) != {"id", "subject", "value"}:
                raise ValueError
            key, subject, value = item["id"], item["subject"], item["value"]
            if not isinstance(key, str) or not re.fullmatch("[a-f0-9]{32}", key):
                raise ValueError
            if not isinstance(subject, str) or not 0 < len(subject.strip()) <= 60 or not subject.isprintable():
                raise ValueError
            subject = subject.strip()
            if not decide(self.server.cfg, value):
                raise ValueError
            with database() as db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("""INSERT OR IGNORE INTO tasks(id,subject,value,state,version,created,trigger)
                              VALUES(?,?,?,'pending',?,?,'本机定时扫描')""",
                           (key, subject, value, self.server.cfg["version"], now()))
                row = dict(db.execute("SELECT * FROM tasks WHERE id=?", (key,)).fetchone())
            if (row["subject"], row["value"]) != (subject, value):
                return self.send_data("编号已用于其他内容", 409)
            return self.send_data(row)
        except (ValueError, RecursionError):
            return self.send_data("缺项或格式有误，请检查编号和选项", 400)
        except sqlite3.Error:
            return self.send_data("无法写入，请稍后用相同编号重试", 503)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    cfg = read_config(BASE / "project.json")
    with database() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS tasks(
            id TEXT PRIMARY KEY, subject TEXT, value TEXT, state TEXT, version TEXT,
            created TEXT, trigger TEXT, result TEXT, action TEXT, run TEXT, finished TEXT)""")
    stop = threading.Event()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as srv:
        srv.cfg = cfg
        t = threading.Thread(target=worker, args=(cfg, stop), daemon=True)
        t.start()
        print(f"http://127.0.0.1:{srv.server_port}/", flush=True)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()
            t.join(6)


if __name__ == "__main__":
    main()
