# Builds index.html from src.html (fills the WhatsApp link). python3 build.py
from urllib.parse import quote
WA = "https://wa.me/972548088520?text=" + quote("היי אלמוג, הגעתי מהאתר. רציתי לבדוק תאריך לאירוע")
open('index.html', 'w').write(open('src.html').read().replace('{{WA}}', WA))
print('ok')
