import json, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200 if self.path=="/health" else 404)
        self.send_header("Content-Type","application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"status":"ok"} if self.path=="/health" else {"error":"not found"}).encode())
class TestAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=HTTPServer(("127.0.0.1",0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url=f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
    def test_health(self):
        with urlopen(self.url+"/health") as r:
            self.assertEqual(r.status,200)
            self.assertEqual(json.load(r),{"status":"ok"})
    def test_missing(self):
        with self.assertRaises(HTTPError) as ctx:
            urlopen(self.url+"/missing")
        self.assertEqual(ctx.exception.code,404)
if __name__=="__main__":
    unittest.main()
