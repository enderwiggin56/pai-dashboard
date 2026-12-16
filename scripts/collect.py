"""Dependency-free, bounded RSS/Atom collection. Run from any directory."""
import html.entities
import concurrent.futures, datetime as dt, email.utils, hashlib, html, json, re, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
from editorial import classify_priority, DIMEFIL, PIRS
from briefing import military_event, headline_regions, newsworthiness, us_military
from pagefeeds import PAGE_SOURCES, to_feed
from topics import defense_topics
from feed_discovery import advertised_feed
from rights import load_policy, enabled_names, item_allowed, permitted_archive

ROOT = Path(__file__).resolve().parents[1]
NOW = dt.datetime.now(dt.timezone.utc)
SCHEMA_VERSION = 8
SOURCES = [
 ('RealClearDefense', 'https://www.realcleardefense.com/index.xml', 'News', ''),
 ('NPR', 'https://feeds.npr.org/1004/rss.xml', 'News', ''),
 ('OTH Journal', 'https://othjournal.com/feed/', 'Journal', ''),
 ('Brookings', 'https://www.brookings.edu/feed/', 'Research', ''),
 ('Journal of Indo-Pacific Affairs', 'https://www.airuniversity.af.edu/JIPA/', 'Journal', 'INDOPACOM'),
 ('China Aerospace Studies Institute', 'https://www.airuniversity.af.edu/CASI/', 'Research', 'INDOPACOM'),
 ('Military Review & Army journals', 'https://www.armyupress.army.mil/Journals/', 'Journal', ''),
 ('Army branch journals', 'https://www.lineofdeparture.army.mil/', 'Journal', ''),
 ('Air & Space Power Journal', 'https://www.airuniversity.af.edu/ASPJ/', 'Journal', ''),
 ('Congressional Research Service', 'https://www.congress.gov/crs-products', 'Research', ''),

 ('UK Ministry of Defence','https://www.gov.uk/government/organisations/ministry-of-defence.atom','Official',''),
 ('UK FCDO','https://www.gov.uk/government/organisations/foreign-commonwealth-development-office.atom','Official',''),
 ('BBC World','https://feeds.bbci.co.uk/news/world/rss.xml','News',''),
 ('BBC Africa','https://feeds.bbci.co.uk/news/world/africa/rss.xml','News','AFRICOM'),
 ('BBC Middle East','https://feeds.bbci.co.uk/news/world/middle_east/rss.xml','News','CENTCOM'),
 ('BBC Asia','https://feeds.bbci.co.uk/news/world/asia/rss.xml','News',''),
 ('BBC Latin America','https://feeds.bbci.co.uk/news/world/latin_america/rss.xml','News','SOUTHCOM'),
 ('U.S. Army','https://www.army.mil/rss/static/1.xml','Official',''),
 ('U.S. Air Force','https://www.af.mil/DesktopModules/ArticleCS/RSS.ashx?ContentType=1&Site=1&max=30','Official',''),
 ('DVIDS','https://www.dvidshub.net/rss/news','Official',''),
 ('RUSI publications','https://www.rusi.org/rss/latest-publications.xml','Research',''),
 ('Parameters','https://press.armywarcollege.edu/parameters/recent.rss','Journal',''),
 ('Naval War College Review','https://digital-commons.usnwc.edu/nwc-review/recent.rss','Journal',''),
 ('UN News','https://news.un.org/feed/subscribe/en/news/all/rss.xml','Official',''),
 ('CISA advisories','https://www.cisa.gov/cybersecurity-advisories/all.xml','Official',''),
 ('Justice Department','https://www.justice.gov/news/rss?type=press_release','Official',''),
 ('IAEA','https://www.iaea.org/feeds/topnews','Official',''),
 ('Federal Reserve','https://www.federalreserve.gov/feeds/press_all.xml','Official',''),
 ('EIA Today in Energy','https://www.eia.gov/rss/todayinenergy.xml','Official',''),
 ('War on the Rocks','https://warontherocks.com/feed/','Research',''),
 ('Modern War Institute','https://mwi.westpoint.edu/feed/','Research',''),
 ('Atlantic Council','https://www.atlanticcouncil.org/feed/','Research',''),
 ('DFRLab','https://dfrlab.org/feed/','Research',''),
 ('Jamestown Foundation','https://jamestown.org/feed/','Research',''),
 ('USNI News','https://news.usni.org/feed','News',''),
 ('Breaking Defense','https://breakingdefense.com/feed/','News',''),
 ('Al Jazeera','https://www.aljazeera.com/xml/rss/all.xml','News',''),
 ('France 24','https://www.france24.com/en/rss','News',''),
 ('Deutsche Welle','https://rss.dw.com/rdf/rss-en-world','News',''),
 ('Bellingcat','https://www.bellingcat.com/feed/','Research',''),
 ('InSight Crime','https://insightcrime.org/feed/','Research','SOUTHCOM'),
 ('U.S. Navy','https://www.navy.mil/DesktopModules/ArticleCS/RSS.ashx?ContentType=1&Site=1067&max=30','Official',''),
 ('Defense News','https://www.defensenews.com/arc/outboundfeeds/rss/?outputType=xml','News',''),
 ('Defense One','https://www.defenseone.com/rss/all/','News',''),
 ('The National Interest','https://nationalinterest.org/feed','Research',''),
 ('Foreign Policy','https://foreignpolicy.com/feed/','Research',''),
 ('C4ISRNET','https://www.c4isrnet.com/arc/outboundfeeds/rss/?outputType=xml','News',''),
 ('The Diplomat','https://thediplomat.com/feed/','Research','INDOPACOM'),
 ('The War Zone','https://www.twz.com/feed','News',''),
 ('The Aviationist','https://theaviationist.com/feed/','News',''),
 ('RAND','https://www.rand.org/pubs/new.xml','Research',''),
 ('Mitchell Institute','https://mitchellaerospacepower.org/feed/','Research',''),
 ('Institute for the Study of War','https://understandingwar.org/','Research',''),
 ('CSIS','https://www.csis.org/','Research',''),
]
COUNTRIES = {
 'China':('INDOPACOM','china|chinese|beijing|pla'), 'North Korea':('INDOPACOM','north korea|pyongyang'),
 'Russia':('EUCOM','russia|russian|moscow'), 'Ukraine':('EUCOM','ukraine|ukrainian|kyiv'),
 'Iran':('CENTCOM','iran|iranian|tehran'), 'Israel':('CENTCOM','israel|israeli'),
 'Iraq':('CENTCOM','iraq|iraqi'), 'Syria':('CENTCOM','syria|syrian'),
 'Yemen':('CENTCOM','yemen|houthi'), 'Saudi Arabia':('CENTCOM','saudi'),
 'Taiwan':('INDOPACOM','taiwan|taiwanese'), 'India':('INDOPACOM','india|indian'),
 'Pakistan':('CENTCOM','pakistan|pakistani'), 'Japan':('INDOPACOM','japan|japanese'),
 'South Korea':('INDOPACOM','south korea|seoul'), 'Philippines':('INDOPACOM','philippines|philippine'),
 'Sudan':('AFRICOM','sudan|sudanese'), 'Somalia':('AFRICOM','somalia|somali'),
 'Nigeria':('AFRICOM','nigeria|nigerian'), 'Mali':('AFRICOM','mali|malian'),
 'Libya':('AFRICOM','libya|libyan'), 'DR Congo':('AFRICOM','congo|congolese'),
 'Venezuela':('SOUTHCOM','venezuela|venezuelan'), 'Brazil':('SOUTHCOM','brazil|brazilian'),
 'Colombia':('SOUTHCOM','colombia|colombian'), 'Mexico':('NORTHCOM','mexico|mexican'),
 'Canada':('NORTHCOM','canada|canadian'), 'United States':('NORTHCOM','united states|u\\.s\\.|pentagon'),
 'United Kingdom':('EUCOM','united kingdom|britain|british'), 'France':('EUCOM','france|french'),
 'Germany':('EUCOM','germany|german'), 'Poland':('EUCOM','poland|polish'),
 'Australia':('INDOPACOM','australia|australian'), 'New Zealand':('INDOPACOM','new zealand'),
 'Jordan':('CENTCOM','jordan|jordanian'), 'Lebanon':('CENTCOM','lebanon|lebanese|hezbollah'),
 'Egypt':('CENTCOM','egypt|egyptian'), 'Ethiopia':('AFRICOM','ethiopia|ethiopian|tigray'),
 'South Sudan':('AFRICOM','south sudan'), 'Burkina Faso':('AFRICOM','burkina faso'),
 'Myanmar':('INDOPACOM','myanmar|burma'), 'Cuba':('SOUTHCOM','cuba|cuban'),
 'Ecuador':('SOUTHCOM','ecuador|ecuadorian'), 'Haiti':('SOUTHCOM','haiti|haitian'),
}
TOPICS={'Force structure':'division|brigade|force structure|reorganiz|formation', 'Modernization':'moderniz|acquisition|prototype|procurement|weapon|missile|drone|fighter|submarine', 'Doctrine & training':'doctrine|exercise|training|warfighting', 'Cyber & space':'cyber|satellite|space force|electronic warfare', 'Politics & security':'minister|president|election|sanction|diploma|security|military|defen[cs]e|war|conflict|attack'}
def clean(value):
 return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',value or ''))).strip()
def classify(text, preset=''):
 countries=[c for c,(_,pattern) in COUNTRIES.items() if re.search(r'\b(?:'+pattern+r')\b',text,re.I)]
 aors=sorted(set(([preset] if preset else [])+[COUNTRIES[c][0] for c in countries]))
 topics=[t for t,p in TOPICS.items() if re.search(r'\b(?:'+p+r')\w*\b',text,re.I)]
 return countries,aors,topics
def timestamp(raw):
 try:
  value=email.utils.parsedate_to_datetime(raw)
 except (ValueError,TypeError):
  try: value=dt.datetime.fromisoformat(raw.replace('Z','+00:00'))
  except (ValueError,AttributeError): return None
 if not value.tzinfo: value=value.replace(tzinfo=dt.timezone.utc)
 return value.astimezone(dt.timezone.utc).isoformat()
def fetch(source):
 name,url,kind,preset=source
 if name not in enabled_names(load_policy()): raise ValueError('Source is not enabled for collection')
 if load_policy()['sources'][name].get('discoverFeed'):url=advertised_feed(url)
 req=urllib.request.Request(url,headers={'User-Agent':'PAI-Dashboard/1.0 public RSS reader'})
 with urllib.request.urlopen(req,timeout=25) as response:
  raw=response.read(4_000_001)
 if len(raw)>4_000_000: raise ValueError('Feed exceeds size limit')
 raw=re.sub(rb'&([A-Za-z][A-Za-z0-9]+);',lambda m: ('&#'+str(html.entities.name2codepoint[m[1].decode()])+';').encode() if m[1].decode() in html.entities.name2codepoint and m[1] not in (b'amp',b'lt',b'gt',b'quot',b'apos') else m[0],raw)
 root=to_feed(raw,name,url) if name in PAGE_SOURCES else ET.fromstring(raw)
 if root.tag.split('}')[-1] not in ('rss','feed','RDF'): raise ValueError('Response is not an RSS or Atom feed')
 rows=[]
 for item in root.iter():
  if item.tag.split('}')[-1] not in ('item','entry'): continue
  fields={child.tag.split('}')[-1]:child for child in item}
  def val(key): return ''.join(fields[key].itertext()) if key in fields else ''
  title=clean(val('title')); link=val('link').strip()
  if not link:
   link=next((c.attrib.get('href','') for c in item if c.tag.split('}')[-1]=='link' and c.attrib.get('rel','alternate')=='alternate'),'')
  if not title or urllib.parse.urlparse(link).scheme not in ('https','http'): continue
  notices=clean(val('rights')+' '+val('copyright')+' '+val('description')+' '+val('summary'))
  if not item_allowed(title,notices): continue
  # RSS may contain excerpts, but only headline text informs classification.
  description=''
  countries,aors,topics=classify(title+' '+description,preset)
  priority=classify_priority(title,description)
  relevant=r'\b(?:military|defen[cs]e|conflict|security|nuclear|troops|navy|army|air force|war|warfare|missiles?|drones?|diplomacy|sanctions?|president|minister|election|offensive|ceasefire|peace talks|nato|weapons?|intelligence|terrorism|insurgent|rebels?|airspace|deterrence|cyber|satellite|force structure|modernization|combat|joint exercise|procurement)\b'
  if not priority['dimefil'] and not priority['pirs'] and not newsworthiness(title,kind,name)[0]: continue
  if kind=='News' and not newsworthiness(title,kind,name)[0]: continue
  if kind=='Official' and re.search(r'\b(?:awards?|honor|honoring|celebration|chef|culinary|suicide|spouses?|families|nursing|cold case|i am the|community service|rodeo)\b',title,re.I): continue
  if kind=='Research' and any(x in link for x in ('/podcasts/','/members-event-recordings/','/events/')): continue
  if name=='DVIDS' and not newsworthiness(title,kind,name)[0]:continue
  date=timestamp(val('pubDate') or val('published') or val('updated') or val('date'))
  if date and dt.datetime.fromisoformat(date)>NOW+dt.timedelta(hours=12): continue
  # Show only headline evidence. Matching against excerpts is disclosed without
  # republishing long publisher text or implying full-text corroboration.
  headline_ids={m['id'] for m in classify_priority(title)['pirs']}
  for match in priority['pirs']:
   match['basis']='headline' if match['id'] in headline_ids else 'feed excerpt'
   match.pop('evidence')
  subtype='Journal article' if kind=='Journal' else 'Research / commentary' if kind=='Research' else 'Official statement' if kind=='Official' else 'News reporting'
  services=[s for s,p in {'Army':r'army|soldier|land force','Navy':r'navy|naval|sailor','Air Force':r'air force|airmen|airman','Marine Corps':r'marine corps|marines','Space Force':r'space force|guardian','Coast Guard':r'coast guard'}.items() if re.search(r'\b(?:'+p+r')\b',title+' '+description,re.I)]
  news_score,news_label=newsworthiness(title,kind,name)
  score,event=military_event(title)
  if kind in ('Research','Journal'):score=0
  regions=headline_regions(title,COUNTRIES,preset)
  if not regions:regions=headline_regions(description,COUNTRIES,preset)
  preference=(16-priority['primaryPir']) if priority['primaryPir'] else 0
  author=clean(val('creator') or val('author'))[:200]
  rows.append(dict(id=hashlib.sha256(link.encode()).hexdigest()[:16],title=title,url=link,source=name,author=author,kind=kind,subtype=subtype,published=date,countries=countries,aors=sorted(set(aors+regions)),topics=topics,defenseTopics=defense_topics(title),services=services,militaryScore=score,event=event,newsScore=news_score,newsLabel=news_label,briefRegions=regions,readingOrder=preference,initiative=us_military(title,name)))
 return rows[:100]
def main():
 target=ROOT/'site/data/feed.json'
 old=json.loads(target.read_text(encoding='utf-8')) if target.exists() else {'articles':[],'sources':[]}
 policy=load_policy(); allowed=enabled_names(policy)
 old['articles']=permitted_archive(old['articles'],policy)
 status=[]; incoming=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
  jobs={pool.submit(fetch,s):s for s in SOURCES if s[0] in allowed}
  for job in concurrent.futures.as_completed(jobs):
   name,url,kind,_=jobs[job]
   previous=next((s for s in old['sources'] if s['name']==name),{})
   try:
    rows=job.result(); incoming.extend(rows)
    status.append(dict(name=name,url=url,kind=kind,method='Publisher index' if name in PAGE_SOURCES else 'RSS feed',ok=True,count=len(rows),checked=NOW.isoformat(),lastSuccess=NOW.isoformat()))
   except Exception as exc:
    print(name+': '+str(exc))
    status.append(dict(name=name,url=url,kind=kind,ok=False,count=0,checked=NOW.isoformat(),lastSuccess=previous.get('lastSuccess')))
 # Preserve prior entries through outages; keep a bounded 90-day rolling archive.
 healthy={s['name'] for s in status if s['ok']}
 # Rebuild successful source entries when the selection rules change.
 by_url={a['url']:a for a in old['articles'] if old.get('schemaVersion')==SCHEMA_VERSION or a['source'] not in healthy}
 for a in by_url.values():
  for private in ('pirs','dimefil','primaryPir','adversaryRank'):a.pop(private,None)
  if 'militaryScore' not in a:
   a['militaryScore'],a['event']=military_event(a['title']);a['briefRegions']=headline_regions(a['title'],COUNTRIES)[:1];a['readingOrder']=0
 for article in incoming: by_url[article['url']]=article
 cutoff=(NOW-dt.timedelta(days=90)).isoformat()
 articles=sorted([a for a in by_url.values() if not a['published'] or a['published']>=cutoff],key=lambda a:a['published'] or '',reverse=True)[:2000]
 seen=set(); unique=[]
 for article in articles:
  key=re.sub(r'\W+','',article['title'].lower())
  if key not in seen: unique.append(article); seen.add(key)
 catalog=json.loads((ROOT/'catalogue.json').read_text(encoding='utf-8')) if (ROOT/'catalogue.json').exists() else old.get('catalogue',[])
 data=dict(schemaVersion=SCHEMA_VERSION,collectedAt=NOW.isoformat(),articles=unique,sources=sorted(status,key=lambda s:s['name']),countries={c:{'aor':v[0]} for c,v in COUNTRIES.items()},catalogue=catalog,sourceCredits={n:r['credit'] for n,r in policy['sources'].items() if n in allowed})
 target.parent.mkdir(parents=True,exist_ok=True)
 temp=target.with_suffix('.tmp'); temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8'); temp.replace(target)
 print(f'{len(unique)} articles; {sum(s["ok"] for s in status)}/{len(status)} feeds healthy')
 if not any(s['ok'] for s in status): raise SystemExit('All feeds failed; inspect source availability')
if __name__=='__main__': main()
