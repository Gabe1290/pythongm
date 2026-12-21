#!/usr/bin/env python3
"""Run web/test/*.test.js in Chromium, for a machine without Node (needs Playwright).

    python3 tools/run_web_node_tests.py [name.test.js ...]

Small stand-ins replace node:test and node:assert/strict. The publish workflow runs the same files with the real Node."""
import functools
import http.server
import json
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

WEB = Path(__file__).resolve().parent.parent / "web"


class Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript"}

    def log_message(self, *args):
        pass


TEST = "export const test=(n,f)=>(window.T??=[]).push([n,f]);export default test;"
ASSERT = """const norm=v=>ArrayBuffer.isView(v)?[...v]:Array.isArray(v)?v.map(norm):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;
const bad=(a,b)=>{throw new Error(JSON.stringify(a)?.slice(0,300)+' != '+JSON.stringify(b)?.slice(0,300))};
const ok=(v,m)=>{if(!v)throw new Error(m||"not ok")};
const fits=(e,w,m)=>{if(!w||typeof w==='string')return;if(w instanceof RegExp){w.test(String(e))||bad(String(e),String(w));return}if(w.prototype!==undefined&&(w===Error||w.prototype instanceof Error)){e instanceof w||bad(String(e),w.name);return}if(typeof w==='function'){w(e)===true||bad(String(e),'predicate');return}for(const k in w)norm(w[k])===norm(e[k])||bad(e[k],w[k])};
const fn=(v,m)=>ok(v,m);
export default Object.assign(fn,{ok,notEqual(a,b){Object.is(a,b)&&bad(a,b)},match(a,r){r.test(a)||bad(a,String(r))},throws(f,w){try{f()}catch(e){fits(e,w);return}throw new Error('did not throw')},async rejects(f,w){try{await(typeof f==='function'?f():f)}catch(e){fits(e,w);return}throw new Error('did not reject')},equal(a,b,m){Object.is(a,b)||bad([m,a],b)},deepEqual(a,b){JSON.stringify(norm(a))===JSON.stringify(norm(b))||bad(norm(a),norm(b))}});"""
FILES = ("export const readFileSync=(u)=>{const x=new XMLHttpRequest();x.open('GET',u,false);x.send();return x.responseText};"
         "export const readdirSync=()=>" + json.dumps(sorted(p.name for p in (WEB / "src").iterdir())))
SHIM = ('<script type=importmap>{"imports":{"node:test":"/T.js","node:assert/strict":"/A.js","node:fs":"/F.js"}}</script>')
RUN = """async f=>{await import(f);const o=[];for(const [n,t] of window.T){
  try{await t();o.push('ok   '+n)}catch(e){o.push('FAIL '+n+': '+e.message)}}return o}"""


def _answer(content_type, body):
    return lambda route: route.fulfill(content_type=content_type, body=body)


def main(names):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(WEB)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    failed = total = 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name in names or sorted(f.name for f in (WEB / "test").glob("*.test.js")):
            page = browser.new_page()
            for path, kind, body in (("shim.html", "html", SHIM), ("T.js", "javascript", TEST), ("A.js", "javascript", ASSERT),
                                     ("F.js", "javascript", FILES)):
                page.route(f"**/{path}", _answer(f"text/{kind}", body))
            page.goto(f"http://127.0.0.1:{server.server_port}/shim.html")
            for line in page.evaluate(RUN, f"/test/{Path(name).name}"):
                total += 1
                failed += line.startswith("FAIL")
                print(f"{Path(name).name}: {line}")
            page.close()
        browser.close()
    server.shutdown()
    print(f"{total - failed} passed, {failed} failed")
    return 1 if failed or not total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
