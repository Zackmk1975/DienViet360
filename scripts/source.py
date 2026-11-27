from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from html.parser import HTMLParser
from urllib.request import urlopen, Request
from urllib.parse import urlparse, parse_qs, urljoin
from pathlib import Path
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor
import re, json, time, threading, unicodedata, hashlib, os, webbrowser
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'site'/'data'
BASE='https://baolamdong.vn/lich-cup-dien'; GIS='https://truongdinh018.github.io/GeoVN/data/'
TZ=timezone(timedelta(hours=7)); TTL=1800
NAMES='Hà Nội|Cao Bằng|Tuyên Quang|Điện Biên|Lai Châu|Sơn La|Lào Cai|Thái Nguyên|Lạng Sơn|Quảng Ninh|Bắc Ninh|Phú Thọ|Hải Phòng|Hưng Yên|Ninh Bình|Thanh Hóa|Nghệ An|Hà Tĩnh|Quảng Trị|Huế|Đà Nẵng|Quảng Ngãi|Gia Lai|Khánh Hòa|Đắk Lắk|Lâm Đồng|Đồng Nai|Hồ Chí Minh|Tây Ninh|Đồng Tháp|Vĩnh Long|An Giang|Cần Thơ|Cà Mau'.split('|')
def norm(s):
 return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFD',str(s).lower().replace('đ','d')).encode('ascii','ignore').decode()).strip()
def key(s):return norm(s).replace(' ','-')
PROVINCES={key(n):n for n in NAMES}
ALIASES={'binh-thuan':'lam-dong','dak-nong':'lam-dong','ba-ria-vung-tau':'ho-chi-minh','binh-duong':'ho-chi-minh','quang-nam':'da-nang','ninh-thuan':'khanh-hoa','phu-yen':'dak-lak','binh-dinh':'gia-lai','kon-tum':'quang-ngai','binh-phuoc':'dong-nai','long-an':'tay-ninh','tien-giang':'dong-thap','ben-tre':'vinh-long','tra-vinh':'vinh-long','kien-giang':'an-giang','hau-giang':'can-tho','soc-trang':'can-tho','bac-lieu':'ca-mau','ha-giang':'tuyen-quang','yen-bai':'lao-cai','bac-kan':'thai-nguyen','bac-giang':'bac-ninh','vinh-phuc':'phu-tho','hoa-binh':'phu-tho','hai-duong':'hai-phong','thai-binh':'hung-yen','ha-nam':'ninh-binh','nam-dinh':'ninh-binh','quang-binh':'quang-tri','thua-thien-hue':'hue'}
def now():return datetime.now(TZ).isoformat(timespec='seconds')
def load(path, default):
 try:return json.loads(path.read_text(encoding='utf8'))
 except (OSError,ValueError):return default
def save(path,obj):
 temp=path.with_suffix('.tmp');temp.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf8');temp.replace(path)
urls={}; root_checked=0; root_failed=0; root_lock=threading.Lock()
def get(url,limit=20_000_000):
 with urlopen(Request(url,headers={'User-Agent':'DienViet360/2.0','Accept':'*/*'}),timeout=22) as r:
  b=r.read(limit+1)
  if len(b)>limit:raise ValueError('Dữ liệu vượt giới hạn')
  return b.decode('utf-8','replace')
class Page(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.parts=[];self.links=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ('script','style','noscript'):self.skip+=1
  if t=='a':self.links.append(dict(a).get('href',''))
 def handle_endtag(self,t):
  if t in ('script','style','noscript') and self.skip:self.skip-=1
 def handle_data(self,d):
  if not self.skip and d.strip():self.parts.append(d.strip())
def discover():
 global root_checked,root_failed,urls
 with root_lock:
  if time.time()-root_checked<3600:return
  if time.time()-root_failed<120:raise ValueError("Nguồn danh mục tạm không kết nối được")
  try:p=Page();p.feed(get(BASE))
  except Exception:
   root_failed=time.time();raise
  found={}
  for h in p.links:
   u=urljoin(BASE,h);v=urlparse(u)
   if v.netloc!='baolamdong.vn':continue
   m=re.fullmatch(r'/lich-cup-dien/(?:tinh|thanh-pho)-([a-z0-9-]+)/?',v.path)
   if m and m[1] in PROVINCES:found[m[1]]=u.split('?')[0].split('#')[0]
  if not found:
   root_failed=time.time();raise ValueError('Không tìm thấy liên kết tỉnh trên nguồn')
  urls=found;root_checked=time.time()
DATE=r'(\d{1,2})/(\d{1,2})/(\d{4})\s+(\d{1,2}):(\d{2})\s*[-–—]\s*(\d{1,2}):(\d{2})'
FIELD=r'(Khu vực điện lực|Xã\s*/\s*phường|Địa điểm ảnh hưởng|Lý do|Nguồn)\s*:\s*'
def parse(text,province,url):
 p=Page();p.feed(text);s=re.sub(r'\s+',' ',' '.join(p.parts));matches=list(re.finditer(DATE,s));out={}
 for i,m in enumerate(matches):
  segment=s[m.end():matches[i+1].start() if i+1<len(matches) else len(s)]
  segment=re.split(r'(?i)(?:Lịch cúp điện [^:]{0,90} (?:hôm nay|ngày mai|sắp tới)|Câu hỏi thường gặp|Hỏi đáp|Tin mới nhất)',segment,maxsplit=1)[0]
  fields=list(re.finditer(FIELD,segment,re.I));d={}
  for j,f in enumerate(fields):
   k=norm(f[1]);d[k]=segment[f.end():fields[j+1].start() if j+1<len(fields) else min(len(segment),f.end()+220)].strip()
  area=d.get('dia diem anh huong','');ward=d.get('xa phuong','');unit=d.get('khu vuc dien luc','')
  if not area or not unit:continue
  try:
   day,month,year,h1,m1,h2,m2=map(int,m.groups());start=datetime(year,month,day,h1,m1,tzinfo=TZ);end=datetime(year,month,day,h2,m2,tzinfo=TZ)
   if end<=start:end+=timedelta(days=1)
  except ValueError:continue
  ident=hashlib.sha256(f'{province}|{start}|{end}|{norm(area)}|{norm(unit)}'.encode()).hexdigest()[:16]
  out[ident]={'id':ident,'province':province,'ward':ward,'area':area,'unit':unit,'reason':d.get('ly do','')[:500],'start':start.isoformat(),'end':end.isoformat(),'source':url,'sourceStatus':segment[:fields[0].start()].strip()[:100] if fields else ''}
 update=re.search(r'Cập nhật lúc\s*(\d{1,2}:\d{2})\s*ngày\s*(\d{1,2}/\d{1,2}/\d{4})',s,re.I)
 # Zero results cannot establish completeness: retain previous cache and surface error.
 if not out:raise ValueError('Không nhận diện được lịch; có thể nguồn đổi cấu trúc hoặc chưa đăng lịch')
 return {'rows':list(out.values()),'fetchedAt':now(),'sourceUpdated':f'{update[1]} {update[2]}' if update else None,'url':url}
