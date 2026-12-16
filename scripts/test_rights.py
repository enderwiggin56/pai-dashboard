"""No network: verify collection cannot revive paused or unknown sources."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import collect
from rights import load_policy, enabled_names, item_allowed, permitted_archive

class RightsTests(unittest.TestCase):
 def test_register_covers_every_configured_endpoint(self):
  self.assertEqual({s[0] for s in collect.SOURCES},set(load_policy()['sources']))

 def test_unknown_and_paused_articles_are_removed(self):
  rows=[{'source':n,'title':'Military exercise begins'} for n in ['U.S. Army','Unknown','Institute for the Study of War']]
  self.assertEqual([a['source'] for a in permitted_archive(rows,load_policy())],['U.S. Army'])

 def test_commercial_mode_excludes_conditional_sources(self):
  p=copy.deepcopy(load_policy());p['operatingMode']='commercial'
  self.assertNotIn('RUSI publications',enabled_names(p))
  self.assertNotIn('Atlantic Council',enabled_names(p))
  self.assertIn('Justice Department',enabled_names(p))

 def test_paused_fetch_fails_before_network(self):
  with patch('collect.urllib.request.urlopen') as network:
   with self.assertRaises(ValueError):
    collect.fetch(next(s for s in collect.SOURCES if s[0]=='Institute for the Study of War'))
   network.assert_not_called()

 def test_third_party_notices_and_long_titles(self):
  self.assertFalse(item_allowed('Military news','Copyright Reuters'))
  self.assertFalse(item_allowed('word '*61))
  self.assertTrue(item_allowed('Military exercise begins','An official release'))

 def test_outage_cannot_restore_paused_archive(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);(root/'site/data').mkdir(parents=True)
   row={'id':'a','url':'https://example.org/a','title':'Naval exercise begins','source':'U.S. Navy','published':None,'militaryScore':1}
   blocked=dict(row,id='b',url='https://example.org/b',source='The War Zone')
   target=root/'site/data/feed.json'
   target.write_text(json.dumps({'schemaVersion':collect.SCHEMA_VERSION,'articles':[row,blocked],'sources':[]}),encoding='utf-8')
   called=[]
   def outage(source):
    called.append(source[0]);raise OSError('simulated outage')
   with patch.object(collect,'ROOT',root),patch.object(collect,'fetch',side_effect=outage):
    with self.assertRaises(SystemExit): collect.main()
   saved=json.loads(target.read_text(encoding='utf-8'))
   self.assertEqual(set(called),enabled_names(load_policy()))
   self.assertEqual([a['source'] for a in saved['articles']],['U.S. Navy'])
   self.assertTrue(all(s['name'] in enabled_names(load_policy()) for s in saved['sources']))

if __name__=='__main__': unittest.main()
