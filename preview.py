"""Private local review. Open the site and keep this console running."""
import os,webbrowser,threading,urllib.request
from urllib.error import URLError
from pathlib import Path
import time
os.environ['GW_LIVE']='0'
os.environ['GW_PORT']='8742'
url='http://127.0.0.1:8742/'
def ready():
    try:
        with urllib.request.urlopen(url,timeout=2) as res:
            return b'Global Waste 2 Energy' in res.read()
    except (OSError,URLError):
        return False
def open_browser():
    for _ in range(50):
        if ready():
            webbrowser.open_new_tab(url)
            return
        time.sleep(.2)
if __name__=='__main__':
    if ready():
        webbrowser.open_new_tab(url)
    else:
        import app
        print('GW2E website preview | '+url+'\nKeep this window open during review. Press Ctrl+C to stop.',flush=True)
        threading.Thread(target=open_browser,daemon=True).start()
        from waitress import serve
        serve(app.app,host='127.0.0.1',port=8742,threads=8)


