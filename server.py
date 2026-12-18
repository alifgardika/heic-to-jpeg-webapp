#!/usr/bin/env python3
import io, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener
register_heif_opener()
MAX = 60 * 1024 * 1024
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.endswith('/health'):
            b=b'ok'; self.send_response(200); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
        else:
            self.send_response(404); self.end_headers()
    def do_POST(self):
        u=urlparse(self.path)
        if not u.path.endswith('/convert'):
            self.send_response(404); self.end_headers(); return
        n=int(self.headers.get('Content-Length') or 0)
        if n<=0 or n>MAX:
            self.send_response(413); self.end_headers(); self.wfile.write(b'file too large or empty'); return
        data=self.rfile.read(n)
        q=int(parse_qs(u.query).get('quality',['92'])[0]); q=max(50,min(100,q))
        try:
            im=Image.open(io.BytesIO(data)); im.load()
            im=ImageOps.exif_transpose(im)
            if im.mode not in ('RGB','L'): im=im.convert('RGB')
            out=io.BytesIO(); im.save(out,'JPEG',quality=q,subsampling=0 if q>=95 else 1)
            b=out.getvalue()
            self.send_response(200)
            self.send_header('Content-Type','image/jpeg')
            self.send_header('Content-Length',str(len(b)))
            self.send_header('X-Image-Width',str(im.width)); self.send_header('X-Image-Height',str(im.height))
            self.end_headers(); self.wfile.write(b)
        except Exception as e:
            msg=('convert failed: '+str(e)).encode()
            self.send_response(422); self.send_header('Content-Length',str(len(msg))); self.end_headers(); self.wfile.write(msg)
if __name__=='__main__':
    ThreadingHTTPServer(('127.0.0.1',8101),H).serve_forever()
