"""Multi-label defense topics based on explicit headline evidence."""
import re
PATTERNS={
 'Naval & Subsea':r'\b(naval|navy|navies|maritime|subsea|undersea|submarines?|warships?|frigates?|destroyers?|shipbuilding|shipyards?|aircraft carriers?|torpedoes?|sonar|uss|uscgc|fleet)\b',
 'Air & Missile Defense':r'\b(air defen[cs]e|missile defen[cs]e|integrated air|counter[- ]?(uas|uav|drone)|anti[- ]aircraft|interceptors?|intercepts?|intercepted|patriot|thaad|aegis|nasams|s[- ]?[345]00|iron dome|air shield)\b',
 'Space & Satellite':r'\b(space|satellites?|orbital|orbits?|anti[- ]satellite|launch vehicles?|spacecraft|spaceports?)\b',
 'Electronic & Cyber Warfare':r'\b(electronic warfare|electronic attack|electronic protection|spectrum|jamm\w*|spoof\w*|cyber\w*|hack\w*|ransomware|malware|network intrusion|data breach|zero[- ]day|salt typhoon|volt typhoon|gps denial|signals intelligence|sigint)\b',
 'Airpower & Strike':r'\b(airpower|air power|aircraft|aviation|air force|airmen|fighters?|bombers?|jets?|airstrikes?|air strikes?|drones?|uavs?|unmanned aerial|cruise missiles?|hypersonic|long[- ]range fires|f[- ]?(15|16|18|22|35|47)|b[- ]?(2|21|52))\b',
 'Land Posture & Armor':r'\b(army|armies|soldiers?|ground forces|land forces|land warfare|tanks?|armou?r\w*|infantry|brigades?|battalions?|artillery|howitzers?|abrams|bradley|stryker|ground combat)\b'
}
def defense_topics(title):
 return [name for name,pattern in PATTERNS.items() if re.search(pattern,title,re.I)]
