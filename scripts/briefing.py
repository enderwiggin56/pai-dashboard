"""Operational headline selection. The private editorial requirements are tie-breakers.
No generated summaries, casualty counts or event locations are invented.
"""
import re

def military_event(title):
 text=title.lower()
 if re.search(r'\b(could|might|would|should|opinion|commentary|book review|what if|anniversary|remembering|history of)\b',text):return 0,''
 if re.search(r'\b(speech|unga|general assembly|brings receipts|says wants|calls for|urges|combat leader course)\b',text):return 0,''
 if re.search(r'\b(awards?|ceremony|chef|spouse|family|families|honors?|celebrates?|graduation|reading list)\b',text):return 0,''
 # Require more than an isolated word such as "attack" or "strike".
 martial=bool(re.search(r'\b(military|troops?|army|navy|naval|soldiers?|marines?|missiles?|drones?|airstrikes?|warships?|fighters?|jets?|bombers?|combat|forces|artillery|weapons?|arms|nuclear|air defense|air defence|rebels?|houthis?|hezbollah|submarines?|militants?|iran|russia|ukraine|israel|gaza|tigray)\b',text))
 if not martial:return 0,''
 rules=[
  (110,'Combat & operations',r'\b(airstrikes?|invad\w*|invasion|offensives?|attacks?|strikes?|bombard\w*|seiz\w*|captures?|intercepts?|shoots down|shot down|sinks?|sunk|clashes|fighting)\b'),
  (95,'Nuclear & strategic forces',r'\b(nuclear|warhead|icbm|ballistic missile)\b.*\b(tests?|launch\w*|deploy\w*|moves?|alerts?)\b|\b(tests?|launch\w*|deploy\w*)\b.*\b(nuclear|warhead|icbm|ballistic missile)\b'),
  (85,'Deployments & posture',r'\b(deploy\w*|redeploy\w*|mobiliz\w*|withdraw\w*|reinforc\w*|buildup|arrives?|dispatch\w*|sends?|send|moves?|moving|handover|hand over|patrol\w*|transits?)\b'),
  (75,'Weapons & transfers',r'\b(tests?|tested|launch\w*|deliver\w*|transfer\w*|approves?|receives?|supplies|supplying|sells?|sale|arming)\b'),
  (70,'Aircraft & fleet activity',r'\b(crashes?|crashed|maiden flight|first flight|grounded|grounding)\b'),
  (60,'Exercises & readiness',r'\b(exercises?|drills?|wargames?|readiness|training)\b'),
  (50,'Ceasefires & military agreements',r'\b(ceasefire|truce|defen[cs]e pact|military agreement|security treaty)\b'),
 ]
 if re.search(r'\b(threatens?|warns?|pledges?|urges?|calls for|could|may|plans? to|aims? to)\b',text):return 0,''
 for score,label,pattern in rules:
  if re.search(pattern,text):
   if label=='Combat & operations' and re.search(r'\b(exercise|drill|training|simulation|course|strike group)\b',text):continue
   if label=='Combat & operations':
    if re.search(r'\b(seiz\w*|captures?|invasion|offensives?)\b',text):score+=20
    if re.search(r'\b(car.ramming|one soldier|a soldier)\b',text):score-=35
   return score,label
 return 0,''

def headline_regions(title,country_patterns,preset=''):
 hits=[]
 for country,(aor,pattern) in country_patterns.items():
  match=re.search(r'\b(?:'+pattern+r')\b',title,re.I)
  if match:hits.append((match.start(),aor))
 extra={'CENTCOM':r'middle east|persian gulf|hormuz|red sea|gaza|west bank|baghdad|houthi', 'EUCOM':r'nato|baltic|black sea|europe|kyiv|moscow', 'INDOPACOM':r'indo.pacific|south china sea|pacific|taiwan strait|pyongyang', 'AFRICOM':r'sahel|africa|tigray', 'SOUTHCOM':r'latin america|south america|caribbean', 'NORTHCOM':r'north america|alaska|arctic|homeland'}
 for aor,pattern in extra.items():
  match=re.search(pattern,title,re.I)
  if match:hits.append((match.start(),aor))
 regions=[]
 for _,region in sorted(hits):
  if region not in regions:regions.append(region)
 # U.S. involvement abroad is not itself a NORTHCOM event.
 if len(regions)>1 and 'NORTHCOM' in regions:regions.remove('NORTHCOM')
 return regions or ([preset] if preset else [])

# Broad front-page relevance is separate from confirmed military-action labeling.
def newsworthiness(title, kind='News', source=''):
 if source=='DVIDS' and (not re.search(r'\b(deploy\w*|exercise|doctrine|acquisition|procurement|missile|weapon|drone|combat operation|force structure|tactical|tactics)\b',title,re.I) or re.search(r'port visit|leadership|community|heritage|partnership|collaboration|history|honors|personal|retire',title,re.I)):return 0,''
 if re.search(r'\b(retire[sd]?|retirement|scavenger hunt|youth center|service grant|anniversary|awards?|honors?|ceremony|graduation|obituary|book review|leadership summit)\b',title,re.I):return 0,''
 score,label=military_event(title)
 if score:return score,label
 if re.search(r'\b(defen[cs]e|military|naval|army|navy|air force|maritime|missiles?|drones?|weapons?|nuclear|deterrence|warfighters?|combat|brigade|submarines?|aircraft|procurement|arms|warfare|troops?|soldiers?)\b',title,re.I):
  return (45,'Analysis & research') if kind in ('Research','Journal') else (55,'Defense developments')
 if re.search(r'\b(ceasefire|sanctions?|houthi|hezbollah|hamas|nato|invasion|escalation|security|cyber|espionage|terrorism|summit|ukraine|taiwan|gaza)\b',title,re.I):return 40,'Security & policy'
 return 0,''

def us_military(title, source=''):
 topic=re.search(r'\b(exercises?|drills?|doctrine|tactics?|tactical|acquisition|procurement|contracts?|moderniz\w*|force structure|reorganiz\w*|training|readiness|weapons?|missiles?|drones?|fighters?|submarines?|warships?|budget|brigades?|warfighting|deploy\w*)\b',title,re.I)
 us=source in ('U.S. Army','U.S. Navy','U.S. Air Force','DVIDS','Military Review & Army journals','Army branch journals') or re.search(r'\b(u\.?s\.?|united states|pentagon|american|usaf|usmc|uss|uscgc|us army|marine corps|space force|congress)\b',title,re.I)
 return bool(topic and us)
