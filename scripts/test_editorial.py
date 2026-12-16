"""Offline checks for broad coverage and misleading threat matches."""
import unittest
from editorial import classify_priority, PIRS, DIMEFIL

class EditorialTests(unittest.TestCase):
 def ids(self,text):return {p['id'] for p in classify_priority(text)['pirs']}
 def test_all_pirs(self):
  examples={1:'Sabotage threatens U.S. critical infrastructure.',2:'Attack targets U.S. troops abroad.',3:'Drone attack on Japan.',4:'Missile attack targets Taiwan.',5:'Russia continues its invasion.',6:'Fighting continues in Sudan.',7:'China adapts drone tactics.',8:'Russia develops new military capabilities.',9:'China and the United States face nuclear escalation.',10:'Houthis expand proxy activity.',11:'Hackers attack a power grid.',12:'A propaganda campaign uses deepfakes.',13:'A carrier strike group deploys.',14:'Russia updates nuclear doctrine.',15:'Japan signs a defense cooperation treaty.'}
  self.assertEqual(len(PIRS),15)
  for n,text in examples.items():
   with self.subTest(pir=n):self.assertIn(n,self.ids(text))
 def test_dimensions(self):
  examples={'Diplomatic':'Treaty negotiations resume','Informational':'Disinformation campaign exposed','Military':'Naval forces deploy','Economic':'Energy sanctions expand','Financial':'Capital flight pressures currency','Intelligence':'Espionage actors exposed','Law Enforcement / Security':'Counterintelligence arrests disrupt sabotage'}
  self.assertEqual(len(DIMEFIL),7)
  for dimension,text in examples.items():self.assertIn(dimension,classify_priority(text)['dimefil'])
 def test_country_names_are_not_threats(self):
  self.assertEqual(self.ids('China, Russia, Iran and North Korea attend a cultural exhibition.'),set())
 def test_combat_training_is_not_active_conflict(self):
  self.assertNotIn(5,self.ids('The U.S. Air Force completes a combat training course.'))
 def test_no_nuclear_escalation_from_single_actor(self):
  self.assertNotIn(9,self.ids('Russia deploys nuclear weapons.'))
 def test_no_non_nuclear_inference_from_absence(self):
  self.assertNotIn(6,self.ids('Fighting reported in an unnamed area.'))
 def test_priority_order(self):
  result=classify_priority('Houthis attack U.S. troops abroad.')
  self.assertEqual(result['primaryPir'],2)
 def test_adversary_order(self):
  self.assertEqual([classify_priority(x)['adversaryRank'] for x in ['China','Russia','Iran','North Korea']],[0,1,2,3])
 def test_artificial_intelligence_is_not_espionage(self):
  self.assertNotIn('Intelligence',classify_priority('Artificial intelligence improves weather forecasts')['dimefil'])
if __name__=='__main__':unittest.main()
