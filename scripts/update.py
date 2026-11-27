"""Build public JSON from an authorized source, keeping last good snapshots."""
import os, time, json, sys
from urllib.robotparser import RobotFileParser
from pathlib import Path
from source import PROVINCES, ALIASES, BASE, GIS, get, discover, parse, load, save, now
import source

STATE = source.DATA / 'state.json'

def allowed(url, robots):
    return robots.can_fetch('DienViet360',url)

def refresh(previous, enabled, getter=get, discoverer=discover, delay=time.sleep):
    cache = {k:v for k,v in previous.get('cache',{}).items() if k in PROVINCES and isinstance(v,dict) and isinstance(v.get('rows'),list)}
    errors = {}
    state = {'provinces':PROVINCES,'aliases':ALIASES,'cache':cache,'pending':[], 'errors':errors,'serverTime':now(), 'syncMessage':''}
    if not enabled:
        state['syncMessage']='Chưa bật thu thập nguồn. Quản trị viên cần xác nhận quyền sử dụng dữ liệu và cấu hình ENABLE_SOURCE_SYNC.'
        return state
    try:
        robots=RobotFileParser();robots.parse(getter('https://baolamdong.vn/robots.txt',200000).splitlines())
        if not allowed(BASE,robots): raise ValueError('robots.txt không cho phép truy cập danh mục')
        discoverer()
    except Exception as exc:
        state['syncMessage']='Không tải được danh mục hoặc không được phép truy cập nguồn.'
        errors.update({k:str(exc)[:180] for k in PROVINCES});return state
    wait=max(1.5,robots.crawl_delay('DienViet360') or robots.crawl_delay('*') or 0)
    rate=robots.request_rate('DienViet360') or robots.request_rate('*')
    if rate and rate.requests:wait=max(wait,rate.seconds/rate.requests)
    if wait>20:
        state['syncMessage']='Giới hạn tần suất nguồn quá thấp; cần cấu hình riêng.';return state
    for k in PROVINCES:
        try:
            url=source.urls.get(k)
            if not url:raise ValueError('Nguồn chưa có liên kết tỉnh này')
            if not allowed(url,robots):raise ValueError('robots.txt không cho phép truy cập trang tỉnh')
            delay(wait)
            cache[k]=parse(getter(url),k,url)
        except Exception as exc:
            errors[k]=str(exc)[:180]
        print(k, 'OK' if k not in errors else errors[k], flush=True)
    state['serverTime']=now()
    return state

def main():
    source.DATA.mkdir(parents=True,exist_ok=True)
    # Restored cache takes priority over the empty seed committed with code.
    cached=load(Path('.sync-cache/state.json'),{})
    old=load(STATE,{})
    if cached.get('cache'):old=cached
    state=refresh(old,os.environ.get('ENABLE_SOURCE_SYNC','').lower()=='true')
    save(STATE,state)
    Path('.sync-cache').mkdir(exist_ok=True)
    save(Path('.sync-cache/state.json'),state)
    print(f"Updated snapshot: {len(state['cache'])}/34 provinces, {len(state['errors'])} errors")

if __name__=='__main__': main()
