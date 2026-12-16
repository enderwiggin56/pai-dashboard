"""Bounded adapters for public publisher indexes without working RSS.
Only headline links are collected. Undated headlines stay undated.
"""
from html.parser import HTMLParser
from urllib.parse import urljoin,urlparse
import datetime as dt,re,xml.etree.ElementTree as ET

PAGE_SOURCES={
 'Institute for the Study of War':'https://understandingwar.org/',
 'CSIS':'https://www.csis.org/',
}
class HeadlineLinks(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.href=None;self.parts=[]
 def handle_starttag(self,tag,attrs):
  if tag=='a':self.href=dict(attrs).get('href');self.parts=[]
 def handle_data(self,text):
  if self.href:self.parts.append(text)
 def handle_endtag(self,tag):
  if tag=='a' and self.href:self.links.append((self.href,' '.join(' '.join(self.parts).split())));self.href=None
def to_feed(raw,name,url):
 parser=HeadlineLinks();parser.feed(raw.decode('utf-8','replace'))
 root=ET.Element('rss');channel=ET.SubElement(root,'channel');seen=set()
 for href,title in parser.links:
  link=urljoin(url,href);path=urlparse(link).path
  if urlparse(link).hostname!=urlparse(url).hostname:continue
  if name=='CSIS' and not path.startswith('/analysis/'):continue
  if name=='Institute for the Study of War' and not any(x in path for x in ('/research/','/backgrounder/')):continue
  if len(title)<30 or title.lower() in ('read more','latest update') or link in seen:continue
  seen.add(link);item=ET.SubElement(channel,'item');ET.SubElement(item,'title').text=title;ET.SubElement(item,'link').text=link
  date=re.search(r'(January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}',title)
  if date:
   parsed=dt.datetime.strptime(date.group(),'%B %d, %Y').replace(tzinfo=dt.timezone.utc)
   ET.SubElement(item,'pubDate').text=parsed.isoformat()
  if len(seen)>=35:break
 if not seen:raise ValueError('Publisher index returned no recognized headline links')
 return root
