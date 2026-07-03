"""
Deploy the capstone (Activity 25) as a local web app - a browser chat UI over the handbook
Q&A assistant (RAG + tool + memory + logging). No extra dependencies: Python's built-in http.server.

Run:   python app.py           then open  http://localhost:8000
       python app.py 8080      to use a different port
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(__file__))
from activities.act25_capstone import Assistant
from lib import llm

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
BOT = Assistant() if llm.have_key() else None

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<title>Handbook Assistant - Build Sprint Capstone</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
 body{font-family:system-ui,Segoe UI,Arial;margin:0;background:#0f1117;color:#e6e6e6}
 .wrap{max-width:720px;margin:0 auto;padding:24px;display:flex;flex-direction:column;height:100vh;box-sizing:border-box}
 h1{font-size:20px;margin:0 0 4px} .sub{color:#8b93a7;font-size:13px;margin-bottom:14px}
 #log{flex:1;overflow-y:auto;border:1px solid #232634;border-radius:12px;padding:14px;background:#151823}
 .msg{margin:8px 0;padding:10px 13px;border-radius:12px;max-width:85%;white-space:pre-wrap;line-height:1.4}
 .you{background:#2563eb;color:#fff;margin-left:auto} .bot{background:#222637;border:1px solid #2c3142}
 .row{display:flex;gap:8px;margin-top:12px}
 input{flex:1;padding:12px;border-radius:10px;border:1px solid #2c3142;background:#10131c;color:#fff;font-size:15px}
 button{padding:12px 18px;border:0;border-radius:10px;background:#2563eb;color:#fff;font-size:15px;cursor:pointer}
 button:disabled{opacity:.5} .ex{color:#6f7casd;font-size:12px;margin-top:8px;color:#7681a0}
 .ex b{color:#9aa6c4;cursor:pointer;text-decoration:underline}
</style></head><body><div class="wrap">
 <h1>📘 Handbook Assistant</h1>
 <div class="sub">Capstone: RAG + tool + memory + logging. Answers only from the company handbook, cites the chunk, does math, and refuses what it doesn't know.</div>
 <div id="log"><div class="msg bot">Hi! Ask me about leave, remote work, expenses or reviews. Try telling me your name too.</div></div>
 <div class="ex">Examples: <b onclick="ex(this)">Hi, my name is Dilip. How many annual leave days do I get?</b> · <b onclick="ex(this)">What's 6 + 18?</b> · <b onclick="ex(this)">What is the parental leave policy?</b></div>
 <div class="row"><input id="q" placeholder="Ask the handbook..." autofocus
   onkeydown="if(event.key==='Enter')send()"><button id="b" onclick="send()">Send</button></div>
</div><script>
 const log=document.getElementById('log'),q=document.getElementById('q'),b=document.getElementById('b');
 function add(t,who){const d=document.createElement('div');d.className='msg '+who;d.textContent=t;log.appendChild(d);log.scrollTop=log.scrollHeight;return d;}
 function ex(el){q.value=el.textContent;send();}
 async function send(){const text=q.value.trim();if(!text)return;add(text,'you');q.value='';b.disabled=true;
   const t=add('…','bot');
   try{const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({q:text})});
       const j=await r.json();t.textContent=j.answer;}
   catch(e){t.textContent='Error: '+e;}
   b.disabled=false;q.focus();}
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send(200, PAGE)
        elif self.path == "/health":
            self._send(200, json.dumps({"ok": True, "has_key": BOT is not None}), "application/json")
        else:
            self._send(404, "not found")

    def do_POST(self):
        if self.path != "/ask":
            return self._send(404, "not found")
        length = int(self.headers.get("Content-Length", 0))
        q = json.loads(self.rfile.read(length) or "{}").get("q", "").strip()
        if not BOT:
            answer = "No Gemini key configured. Add GEMINI_API_KEY to .env and restart."
        elif not q:
            answer = "Ask me something about the handbook."
        else:
            try:
                answer = BOT.ask(q)
            except Exception as e:
                answer = f"(model error - likely the free-tier daily quota) {type(e).__name__}"
        self._send(200, json.dumps({"answer": answer}), "application/json")

    def log_message(self, *args):
        pass  # quiet


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Handbook Assistant deployed -> http://localhost:{PORT}")
    print(f"  key configured: {BOT is not None}   (Ctrl-C to stop)")
    srv.serve_forever()
