import sqlite3  
from sources import getnews
from datetime import datetime, timezone



def filter_seen(items):
    conn = sqlite3.connect("seen.db")
    cur = conn.cursor()

    cur.execute("CREATE TABLE IF NOT EXISTS articles ("
    "message_id INTEGER, "
    "link TEXT PRIMARY KEY, " 
    "title TEXT, " 
    "text TEXT, "
    "source TEXT, " 
    "published TEXT, " 
    "time TEXT, " 
    "llm_pass INTEGER, " 
    "sent INTEGER, " \
    "llm_summary TEXT)")

    new = []
    for item in items:
        link = item["link"]
        title = item["title"]
        text = item["descript"]
        time_ = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
        source = item["source"]
        published = item["published"]
        cur.execute("SELECT 1 FROM articles WHERE link = ? AND llm_pass IS NOT NULL", (link,))
        result = cur.fetchone()
        if result == None:
            new.append(item)
            cur.execute("INSERT OR IGNORE INTO articles (link, title, text, time, source, published) VALUES (?,?,?,?,?,?)", (link,title,text,time_,source,published))
    conn.commit()
    return new


def llmpass(new,kept):
    conn = sqlite3.connect("seen.db")
    cur = conn.cursor()
    for item in new:
        link = item["link"]
        if item in kept:
            llm_pass = True 
        else:
            llm_pass = False
        cur.execute("UPDATE OR IGNORE articles SET llm_pass = ? WHERE link = ?", (llm_pass, link))
    conn.commit()

def save_sent(link, message_id):
    conn = sqlite3.connect("seen.db")
    cur = conn.cursor()
    if message_id != None:
        cur.execute("UPDATE articles SET sent = 1, message_id = ? WHERE link = ?",(message_id, link,))
    else:
        cur.execute("UPDATE articles SET sent = 0 WHERE link = ?",(link,))
    conn.commit()
    
def save_llm_summary(link, llm_summary):
    conn = sqlite3.connect("seen.db")
    cur = conn.cursor()
    cur.execute("UPDATE OR IGNORE articles SET llm_summary = ? WHERE link = ?", (llm_summary, link,))
    conn.commit()

def unsend():
    conn = sqlite3.connect("seen.db")
    cur = conn.cursor()
    unsend_group = cur.execute("SELECT link, title, llm_summary, text FROM articles WHERE llm_pass = 1 AND sent IS NOT 1").fetchall()
    return unsend_group



def create_last():
    conn = sqlite3.connect("seen.db")
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS last (last_id TEXT PRIMARY KEY, value INTEGER)")
    conn.commit()

def last(n):
    create_last()
    conn = sqlite3.connect("seen.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO last VALUES ('last_id', ?) ON CONFLICT(last_id) DO UPDATE SET value = excluded.value", (n,))
    conn.commit()


def last_update_id():
    create_last()
    conn = sqlite3.connect("seen.db")
    cur = conn.cursor()
    n = cur.execute("SELECT value FROM last").fetchone()
    
    if n is None:
        return 0
    else: 
        return n[0]


if __name__ == "__main__":
    print(filter_seen(getnews()))


