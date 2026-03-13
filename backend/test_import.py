import sys
print('PATH', sys.path)
try:
    import app.db
    print('imported app.db', app.db)
except Exception as e:
    print('import error', e)
