"""Regenerate agent/_assets.py from workbench/index.html + skills/skills.json."""
import base64, pathlib, zlib
root = pathlib.Path(__file__).resolve().parent.parent
def enc(b): return base64.b85encode(zlib.compress(b, 9)).decode()
html, skills = enc((root/"workbench/index.html").read_bytes()), enc((root/"skills/skills.json").read_bytes())
def block(name, s):
    lines = "\n".join(f'    "{s[i:i+100]}"' for i in range(0, len(s), 100))
    return f"{name} = (\n{lines}\n)\n"
header = (root/"agent/_assets.py").read_text(encoding="utf-8").split("_INDEX_B85")[0]
body = header + block("_INDEX_B85", html) + block("_SKILLS_B85", skills) + '''
def index_html() -> bytes:
    return zlib.decompress(base64.b85decode(_INDEX_B85))

def skills() -> list:
    return json.loads(zlib.decompress(base64.b85decode(_SKILLS_B85)).decode("utf-8"))
'''
(root/"agent/_assets.py").write_text(body, encoding="utf-8")
print("agent/_assets.py regenerated")
