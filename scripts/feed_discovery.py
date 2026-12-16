"""Discover only an RSS/Atom link advertised by the publisher's page."""
from html.parser import HTMLParser
from urllib.parse import urljoin,urlparse
from urllib.request import Request,urlopen
class FeedLinks(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='link' and a.get('type','').lower() in ('application/rss+xml','application/atom+xml') and 'alternate' in a.get('rel','') and a.get('href'):self.links.append(a['href'])
def advertised_feed(url):
 with urlopen(Request(url,headers={'User-Agent':'PAI-Dashboard/1.0 public RSS reader'}),timeout=20) as r:raw=r.read(2_000_001)
 if len(raw)>2_000_000:raise ValueError('Discovery page exceeds size limit')
 p=FeedLinks();p.feed(raw.decode('utf-8','replace'))
 for href in p.links:
  link=urljoin(url,href)
  if urlparse(link).scheme=='https':return link
 raise ValueError('No publisher-advertised RSS/Atom feed found; use publisher link')
