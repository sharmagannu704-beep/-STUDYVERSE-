from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import sqlite3,json,hashlib,secrets,time,os
BASE=Path(__file__).resolve().parent
DB=BASE/"studyverse.db"
PORT=int(os.environ.get("PORT","8000"))
SESSIONS={}
def conn():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init():
 with conn() as c:
  c.executescript("""
  CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE,salt TEXT,pwhash TEXT,created INTEGER);
  CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY,user_id INTEGER,title TEXT,body TEXT,created INTEGER);
  CREATE TABLE IF NOT EXISTS bookmarks(id INTEGER PRIMARY KEY,user_id INTEGER,item TEXT,created INTEGER,UNIQUE(user_id,item));
  CREATE TABLE IF NOT EXISTS progress(id INTEGER PRIMARY KEY,user_id INTEGER,class_name TEXT,mode TEXT,subject TEXT,chapter TEXT,created INTEGER);
  CREATE TABLE IF NOT EXISTS quizzes(id INTEGER PRIMARY KEY,user_id INTEGER,subject TEXT,score INTEGER,total INTEGER,created INTEGER);
  """)
def hashed(p,s): return hashlib.pbkdf2_hmac("sha256",p.encode(),bytes.fromhex(s),240000).hex()
def reply(h,status,obj):
 b=json.dumps(obj).encode(); h.send_response(status); h.send_header("Content-Type","application/json"); h.send_header("Content-Length",str(len(b))); h.send_header("Cache-Control","no-store"); h.end_headers(); h.wfile.write(b)
class App(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw): super().__init__(*a,directory=str(BASE/"public"),**kw)
 def log_message(self,*a): pass
 def body(self):
  n=int(self.headers.get("Content-Length","0"))
  if n>1000000: raise ValueError("Request too large")
  return json.loads(self.rfile.read(n) or b"{}")
 def uid(self): return SESSIONS.get(self.headers.get("Authorization","").replace("Bearer ",""))
 def do_GET(self):
  if self.path=="/api/health": return reply(self,200,{"ok":True})
  if self.path=="/api/me":
   u=self.uid()
   if not u:return reply(self,401,{"error":"Sign in first"})
   with conn() as c:r=c.execute("SELECT id,username FROM users WHERE id=?",(u,)).fetchone()
   return reply(self,200,dict(r))
  if self.path=="/api/data":
   u=self.uid()
   if not u:return reply(self,401,{"error":"Sign in first"})
   with conn() as c:
    d={k:[dict(x) for x in c.execute(q,(u,))] for k,q in {
     "notes":"SELECT id,title,body,created FROM notes WHERE user_id=? ORDER BY created DESC",
     "bookmarks":"SELECT item,created FROM bookmarks WHERE user_id=? ORDER BY created DESC",
     "progress":"SELECT class_name,mode,subject,chapter,created FROM progress WHERE user_id=? ORDER BY created DESC LIMIT 100",
     "quizzes":"SELECT subject,score,total,created FROM quizzes WHERE user_id=? ORDER BY created DESC LIMIT 50"}.items()}
   return reply(self,200,d)
  return super().do_GET()
 def do_POST(self):
  try:
   d=self.body(); p=self.path
   if p in ("/api/register","/api/login"):
    name=str(d.get("username","")).strip().lower(); pw=str(d.get("password",""))
    with conn() as c:
     row=c.execute("SELECT * FROM users WHERE username=?",(name,)).fetchone()
     if p.endswith("register"):
      if len(name)<3 or len(name)>24 or not name.replace("_","").isalnum():return reply(self,400,{"error":"Username: 3–24 letters, numbers or underscores."})
      if len(pw)<10:return reply(self,400,{"error":"Password must be at least 10 characters."})
      if row:return reply(self,409,{"error":"Username already exists."})
      salt=secrets.token_hex(16); cur=c.execute("INSERT INTO users(username,salt,pwhash,created) VALUES(?,?,?,?)",(name,salt,hashed(pw,salt),int(time.time()))); uid=cur.lastrowid
     else:
      if not row or not secrets.compare_digest(hashed(pw,row["salt"]),row["pwhash"]):return reply(self,401,{"error":"Incorrect username or password."})
      uid=row["id"]
    token=secrets.token_urlsafe(32); SESSIONS[token]=uid
    return reply(self,200,{"token":token,"username":name})
   u=self.uid()
   if not u:return reply(self,401,{"error":"Sign in first"})
   with conn() as c:
    if p=="/api/notes":
     cur=c.execute("INSERT INTO notes(user_id,title,body,created) VALUES(?,?,?,?)",(u,str(d.get("title","Untitled"))[:100],str(d.get("body",""))[:50000],int(time.time())))
     return reply(self,201,{"id":cur.lastrowid})
    if p=="/api/bookmarks":
     item=str(d.get("item","")).strip()[:500]
     if not item:return reply(self,400,{"error":"Enter a bookmark"})
     c.execute("INSERT OR IGNORE INTO bookmarks(user_id,item,created) VALUES(?,?,?)",(u,item,int(time.time())))
     return reply(self,201,{"saved":True})
    if p=="/api/progress":
     c.execute("INSERT INTO progress(user_id,class_name,mode,subject,chapter,created) VALUES(?,?,?,?,?,?)",(u,*[str(d.get(k,""))[:500] for k in ("class_name","mode","subject","chapter")],int(time.time())))
     return reply(self,201,{"saved":True})
    if p=="/api/quizzes":
     c.execute("INSERT INTO quizzes(user_id,subject,score,total,created) VALUES(?,?,?,?,?)",(u,str(d.get("subject",""))[:200],int(d.get("score",0)),int(d.get("total",0)),int(time.time())))
     return reply(self,201,{"saved":True})
   return reply(self,404,{"error":"Not found"})
  except Exception as e:return reply(self,400,{"error":str(e)})
 def do_DELETE(self):
  u=self.uid()
  if not u:return reply(self,401,{"error":"Sign in first"})
  try:n=int(self.path.rsplit("/",1)[1])
  except:return reply(self,400,{"error":"Bad id"})
  with conn() as c:c.execute("DELETE FROM notes WHERE id=? AND user_id=?",(n,u))
  return reply(self,200,{"deleted":True})
if __name__=="__main__":
 init(); print("STUDYVERSE: http://localhost:"+str(PORT)); ThreadingHTTPServer(("0.0.0.0",PORT),App).serve_forever()
