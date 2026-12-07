from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError
import tempfile,threading,unittest
from lab_http_server import handler_for

class LabHttpTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.app=self.root/'sprite-pose-lab';self.app.mkdir();self.evidence=self.root/'evidence/pose'
        (self.evidence/'experiments/R001').mkdir(parents=True);(self.evidence/'experiments/R001/raw.txt').write_bytes(b'POSE_SOURCE')
        (self.root/'evidence/layer').mkdir();(self.root/'evidence/layer/raw.txt').write_bytes(b'OTHER_LAB')
        (self.app/'index.html').write_bytes(b'POSE_VIEWER')
        handler=handler_for(self.app,self.evidence);handler.log_message=lambda *a:None
        self.server=ThreadingHTTPServer(('127.0.0.1',0),handler);threading.Thread(target=self.server.serve_forever,daemon=True).start()
        self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)
        self.url='http://127.0.0.1:'+str(self.server.server_port)
    def test_existing_and_canonical_routes_serve_same_own_bytes(self):
        for suffix in ['/evidence/experiments/R001/raw.txt','/evidence/pose/experiments/R001/raw.txt']:
            with urlopen(self.url+suffix)as r:self.assertEqual(r.read(),b'POSE_SOURCE')
        with urlopen(self.url+'/index.html')as r:self.assertEqual(r.read(),b'POSE_VIEWER')
    def test_sibling_traversal_and_windows_absolute_paths_are_forbidden(self):
        for suffix in ['/evidence/layer/raw.txt','/evidence/%2e%2e/layer/raw.txt','/evidence/%5c..%5clayer/raw.txt','/evidence/C:%5csecret']:
            with self.subTest(suffix=suffix),self.assertRaises(HTTPError)as caught:urlopen(self.url+suffix)
            self.assertEqual(caught.exception.code,403)
            caught.exception.close()
    def test_absent_file_remains_404(self):
        with self.assertRaises(HTTPError)as caught:urlopen(self.url+'/evidence/experiments/R001/no-file.txt')
        self.assertEqual(caught.exception.code,404)
        caught.exception.close()
    def test_link_resolving_outside_evidence_is_forbidden(self):
        link=self.evidence/'escape'
        try:link.symlink_to(self.root/'evidence/layer',target_is_directory=True)
        except OSError as error:self.skipTest('OS denied fixture symlink: '+str(error))
        with self.assertRaises(HTTPError)as caught:urlopen(self.url+'/evidence/escape/raw.txt')
        self.assertEqual(caught.exception.code,403)
        caught.exception.close()
    def test_directory_index_link_outside_root_is_forbidden(self):
        directory=self.evidence/'folder';directory.mkdir();outside=self.root/'outside.html';outside.write_bytes(b'PRIVATE')
        try:(directory/'index.html').symlink_to(outside)
        except OSError as error:self.skipTest('OS denied fixture symlink: '+str(error))
        with self.assertRaises(HTTPError)as caught:urlopen(self.url+'/evidence/folder/')
        self.assertEqual(caught.exception.code,403);caught.exception.close()

if __name__=='__main__':unittest.main()
