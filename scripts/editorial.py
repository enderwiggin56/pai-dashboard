"""Transparent reading-priority rules; matches are not intelligence judgments.

Only supplied headline/description text is inspected. No relationship, conflict,
attribution, or nuclear escalation is inferred from country names alone.
"""
import re

DIMEFIL={
 'Diplomatic':r'diplomac\w*|negotiat\w*|summits?|treat(?:y|ies)|agreements?|ceasefire|peace talks|ambassadors?|foreign minister|state visit|general assembly|protests?',
 'Informational':r'disinformation|misinformation|propaganda|narrative operations?|influence operations?|information (?:warfare|control|operations?)|censorship|deepfakes?|ai.generated|cognitive (?:domain|warfare)|internet shutdown',
 'Military':r'military|troops?|soldiers?|armed forces|army|navy|naval|air force|marines?|missiles?|drones?|weapons?|arming|fighter jets?|arms transfers?|joint exercises?|deploy\w*|combat|airstrikes?|invasion|offensives?|battalion|brigade|defen[cs]e|warfare|war|force posture',
 'Economic':r'sanctions?|tariffs?|trade (?:policy|war|deal|agreement|restrictions?)|export controls?|energy|oil|gas (?:supply|pipeline|exports?)|shipping|ports?|infrastructure investment|economic coercion|supply chains?|critical minerals?',
 'Financial':r'currenc\w*|capital flight|money laundering|illicit financ\w*|terror(?:ist|ism) financ\w*|central bank|interest rates?|sovereign debt|foreign investment|investment strateg\w*|financial (?:networks?|sanctions?|stability)|asset freez\w*|banking crisis|payment systems?|inflation',
 'Intelligence':r'espionage|(?<!artificial )intelligence|sp(?:y|ies|ying)|surveillance|cyber (?:intrusions?|espionage|attacks?)|hack(?:er|ers|ing)?|state.sponsored|threat actors?|classified|reconnaissance',
 'Law Enforcement / Security':r'arrest\w*|indict\w*|counterintelligence|terroris\w*|sabotage|paramilitary|crackdown|law enforcement|security forces|criminal networks?|trafficking|hostages?|kidnapp\w*|extremis\w*',
}
PIRS=[
 'Threats to the U.S. homeland',
 'Threats to U.S. citizens and service members globally',
 'Threats to U.S. allies (NATO, Five Eyes, Japan, South Korea, Philippines, Israel)',
 'Threats to U.S. partner nations (e.g., Ukraine, Taiwan, Jordan)',
 'Status of active conflicts involving nuclear power states',
 'Status of active conflicts involving non-nuclear power states',
 'Trending adversary TTPs (China, Russia, Iran, North Korea — in that order)',
 'Expanding DIMEFIL capabilities of adversaries that may threaten U.S., allies, or partners',
 'Signs of escalation from strategic competition to conflict among nuclear states',
 'Irregular warfare and proxy activity (e.g., Wagner, IRGC-QF, Houthis, Hezbollah)',
 'Targeting of critical infrastructure',
 'Information warfare and cognitive domain operations',
 'Strategic posture or military mobility changes',
 'WMD movement, posture change, or doctrinal updates',
 'Emerging defense/security treaties or military cooperation frameworks',
]
ADV=[r'china|chinese|beijing|people.s liberation army',r'russia|russian|moscow',r'iran|iranian|tehran',r'north korea|dprk|pyongyang']
NUCLEAR=r'united states|(?:u\.s\.|(?-i:US))|american|russia|russian|china|chinese|france|french|united kingdom|british|india|indian|pakistan|pakistani|north korea|israel|israeli'
CONFLICT=r'war|combat|fighting|invasion|airstrike|offensive|hostilities|armed conflict|ceasefire'
THREAT=r'threat\w*|attack\w*|target(?:ed|ing|s)?|kill\w*|hostages?|kidnapp\w*|sabotage|terroris\w*|incursions?|invasion|airstrike|bomb(?:ing|ed|s)?|breach\w*'
def has(pattern,text):return bool(re.search(r'(?<!\w)(?:'+pattern+r')(?!\w)',text,re.I))
def classify_priority(title,description=''):
 # Sentence-local matching limits accidental actor/action pairings across stories.
 text=title+'. '+description
 sentences=[s.strip() for s in re.split(r'(?<=[!?])\s+|(?<=[a-z])\.\s+(?=[A-Z])',text) if s.strip()]
 cats=[name for name,p in DIMEFIL.items() if has(p,text)]
 matches={}
 def add(n,s,reason):
  if n not in matches:matches[n]={'id':n,'reason':reason,'evidence':s[:350]}
 for s in sentences:
  threat=has(THREAT,s);conflict=has(CONFLICT,s);adv=any(has(p,s) for p in ADV)
  if has(r'training|course|exercise|war college|simulation|wargame',s) and not has(r'invasion|airstrike|fighting|ceasefire|hostilities',s):conflict=False
  if threat and has(r'(?:u\.s\.|(?-i:US)) homeland|american homeland|on (?:u\.s\.|(?-i:US)) soil|inside the united states|in the united states|(?:u\.s\.|(?-i:US)) critical infrastructure|american power grid|domestic terror\w*|homeland security',s):add(1,s,'Homeland reference with a threat-related term')
  if threat and has(r'(?:u\.s\.|(?-i:US)) (?:citizens?|troops?|personnel|forces|service members?|embass\w*|bases?)|american (?:citizens?|troops?|personnel|hostages?)',s):add(2,s,'U.S. personnel or citizens with a threat-related term')
  if threat and has(r'nato|five eyes|japan|japanese|south korea|philippines|philippine|israel|israeli|canada|canadian|australia|australian|new zealand|united kingdom|british|france|french|germany|german|poland|polish|baltic|estonia|latvia|lithuania|finland|sweden|norway|romania',s):add(3,s,'An ally reference with a threat-related term; target relationship needs review')
  if threat and has(r'ukraine|ukrainian|taiwan|taiwanese|jordan|jordanian',s):add(4,s,'A partner reference with a threat-related term; target relationship needs review')
  if conflict and has(NUCLEAR,s):add(5,s,'Conflict language alongside a nuclear-armed-state reference; involvement needs review')
  # Do not label conflict non-nuclear merely because a nuclear state is absent.
  if conflict and has(r'sudan|somalia|congo|myanmar|mali|burkina faso|ethiopia|tigray|south sudan',s) and not has(NUCLEAR,s):add(6,s,'Conflict reporting in a non-nuclear-state context; outside involvement needs review')
  if adv and has(r'tactics?|techniques?|procedures?|ttps?|lessons|adapt\w*|methods?|doctrine',s):add(7,s,'Adversary reference with tactics or methods language; a trend is not established')
  if adv and has(r'new|expand\w*|develop\w*|moderniz\w*|capabilit\w*|build\w*|production|field\w*|acqui\w*',s) and cats:add(8,s,'Adversary reference with development or capability language')
  nuclear_actors=sum(has(p,s) for p in [r'united states|(?:u\.s\.|(?-i:US))|american',r'russia|russian',r'china|chinese',r'france|french',r'united kingdom|british',r'india|indian',r'pakistan|pakistani',r'north korea|dprk',r'israel|israeli'])
  if nuclear_actors>=2 and has(r'escalat\w*|brink of war|mobiliz\w*|nuclear alert|nuclear threat|nuclear confrontation',s):add(9,s,'Escalation language and multiple nuclear-state references; not an escalation assessment')
  if has(r'wagner|africa corps|irgc|quds force|houthis?|hezbollah|proxy|proxies|irregular warfare',s):add(10,s,'Named proxy or irregular-warfare reference')
  if threat and has(r'critical infrastructure|power grid|pipeline|undersea cable|subsea cable|water (?:system|utility|treatment)|energy infrastructure|telecom\w*|port infrastructure',s):add(11,s,'Infrastructure reference with a threat-related term')
  if 'Informational' in cats and has(DIMEFIL['Informational'],s):add(12,s,'Information-environment activity described')
  if has(r'deploy\w*|redeploy\w*|mobiliz\w*|force posture|force movement|strategic airlift|sealift|basing|troop buildup|military mobility|carrier strike group',s):add(13,s,'Posture, deployment or mobility language')
  if has(r'nuclear|chemical weapons?|biological weapons?|wmd|warheads?',s) and has(r'mov\w*|deploy\w*|posture|doctrine|alert|transfer|stockpile|test\w*',s):add(14,s,'WMD reference with posture, movement, testing or doctrine language')
  if has(r'treat(?:y|ies)|pact|cooperation|agreement|framework',s) and has(r'defen[cs]e|military|security|armed forces',s):add(15,s,'Defense or security cooperation language')
 ids=sorted(matches)
 # User-provided order is the priority order. Adversary preference breaks ties.
 rank=next((i for i,p in enumerate(ADV) if has(p,text)),4)
 return dict(dimefil=cats,pirs=[matches[n] for n in ids],primaryPir=ids[0] if ids else None,adversaryRank=rank)
