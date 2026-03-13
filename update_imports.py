import pathlib, re
root=pathlib.Path('backend')
for path in root.rglob('*.py'):
    text=path.read_text(encoding='utf-8')
    new=text
    new=re.sub(r'from app\.', 'from backend.app.', new)
    new=re.sub(r'import app', 'import backend.app', new)
    if new!=text:
        path.write_text(new, encoding='utf-8')
        print('Updated',path)
