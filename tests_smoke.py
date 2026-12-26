import os, subprocess, sys, time, urllib.request, json, socket
root=os.path.dirname(__file__)
db=os.path.join(root,'studyverse.db')
if os.path.exists(db): os.remove(db)
proc=subprocess.Popen([sys.executable,'server.py'],cwd=root,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
base='http://127.0.0.1:8000'
def req(path,method='GET',data=None,token=None):
    b=None if data is None else json.dumps(data).encode()
    h={'Content-Type':'application/json'}
    if token:h['Authorization']='Bearer '+token
    r=urllib.request.Request(base+path,data=b,headers=h,method=method)
    try:
      with urllib.request.urlopen(r,timeout=3) as x:return x.status,json.loads(x.read() or b'{}')
    except urllib.error.HTTPError as e:return e.code,json.loads(e.read() or b'{}')
try:
  for _ in range(30):
    try:
      s,d=req('/api/health');break
    except Exception:time.sleep(.1)
  print('health',s,d)
  s,d=req('/api/register','POST',{'username':'audit_user','password':'test-password-123'}); print('register',s,sorted(d.keys())); t=d.get('token')
  s,d=req('/api/me',token=t); print('me',s,d)
  s,d=req('/api/notes','POST',{'title':'Audit note','body':'Test'},t); print('note',s,d); nid=d.get('id')
  s,d=req('/api/bookmarks','POST',{'item':'Class 9 maths'},t); print('bookmark',s,d)
  s,d=req('/api/progress','POST',{'class_name':'9','mode':'School','subject':'Mathematics','chapter':'Number Systems'},t); print('progress',s,d)
  s,d=req('/api/quizzes','POST',{'subject':'Mathematics','score':1,'total':2},t); print('quiz',s,d)
  s,d=req('/api/data',token=t); print('data',s,{k:len(v) for k,v in d.items()})
  s,d=req('/api/notes/'+str(nid),'DELETE',token=t); print('delete',s,d)
  s,d=req('/api/login','POST',{'username':'audit_user','password':'wrong-password'}); print('bad_login',s,d)
finally:
  proc.terminate(); proc.wait(timeout=5)
  if os.path.exists(db): os.remove(db)
