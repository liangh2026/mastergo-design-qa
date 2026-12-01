import json, pathlib, struct, tempfile, unittest, zlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

def png1x1(path):
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    pathlib.Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b'\x00\xff\xff\xff')) + chunk(b'IEND', b''))

class TestDashboard(unittest.TestCase):
    def test_dashboard_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            rep = {'platform': 'pc', 'viewport': {'width': 100, 'height': 50}, 'issues': [
                {'id': 'qa-01', 'category': 'IMPLEMENTATION_MISMATCH', 'severity': 'P2', 'property': 'font-size',
                 'expected': '14px', 'actual': '12px', 'locations': [{'node': 't', 'box': [0, 0, 10, 10], 'actual': '12px'}],
                 'status': '待修复', 'suggestion': '调整至14px'},
                {'id': 'qa-02', 'category': 'NEEDS_CONFIRMATION', 'severity': '待定', 'property': 'mapping',
                 'expected': 'x', 'actual': '1', 'locations': [], 'status': '待确认'}], 'limitations': ['测试']}
            pathlib.Path(f'{tmp}/report.json').write_text(json.dumps(rep))
            png1x1(f'{tmp}/a.png'); png1x1(f'{tmp}/d.png')
            pathlib.Path(f'{tmp}/marks.json').write_text(json.dumps({'design': [{'n': 1, 'x': 1, 'y': 1, 'w': 2, 'h': 2}], 'impl': [{'n': 1, 'x': 1, 'y': 1, 'w': 2, 'h': 2}]}))
            out = f'{tmp}/board.html'
            r = subprocess.run([sys.executable, str(ROOT / 'scripts/dashboard.py'), f'{tmp}/report.json', f'{tmp}/a.png', f'{tmp}/d.png', out, '--marks', f'{tmp}/marks.json'], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            h = pathlib.Path(out).read_text()
            self.assertEqual(h.count('data:image/png;base64,'), 2)
            self.assertIn('待确认事项', h)
            self.assertIn('class="mark"', h)
            self.assertIn('P2 问题', h)

if __name__ == '__main__':
    unittest.main()
