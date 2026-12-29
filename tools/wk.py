import sys,time,json,subprocess,os,random
from selenium import webdriver
from selenium.webdriver import WebKitGTKOptions
from selenium.webdriver.webkitgtk.service import Service
def mk(w=768,h=1024,lang='he',level='pro',extra={}):
  o=WebKitGTKOptions(); o.binary_location='/usr/lib/x86_64-linux-gnu/webkit2gtk-4.1/MiniBrowser'; o.add_argument('--automation')
  d=webdriver.WebKitGTK(options=o,service=Service('/usr/bin/WebKitWebDriver')); d.set_window_size(w,h); d.set_script_timeout(90); d.set_page_load_timeout(60)
  d.get('http://localhost:8790/licenses.html')
  s=dict(lang=lang,level=level,onboarded=True,toured=True,hinted=True,main='guitar',last='map'); s.update(extra)
  d.execute_script("localStorage.setItem('mapat-settings',arguments[0])",json.dumps(s)); d.get('http://localhost:8790/#map'); time.sleep(4); return d
def rss():
  r=subprocess.run("ps -eo rss,args|grep WebKitWebProcess|grep -v grep",shell=True,capture_output=True,text=True).stdout.split('\n'); return max([int(x.split()[0])//1024 for x in r if x.strip()] or [0])
