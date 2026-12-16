import unittest
from briefing import military_event,headline_regions
class BriefingTests(unittest.TestCase):
 def test_military_action(self):self.assertGreater(military_event('Tigray rebels seize airports')[0],0)
 def test_speech_not_top_action(self):self.assertEqual(military_event('Iran president brings receipts of US strikes to UNGA')[0],0)
 def test_speculation_not_action(self):self.assertEqual(military_event('Russia could deploy troops next year')[0],0)
 def test_unrelated_attack(self):self.assertEqual(military_event('Actor attacks critics at film premiere')[0],0)
 def test_course_not_combat(self):self.assertEqual(military_event('68th Rescue Squadron completes Combat Leader Course')[0],0)
 def test_new_missile(self):self.assertEqual(military_event('North Korea Tests New Hypersonic Missile')[1],'Weapons & transfers')
 def test_exercise_not_combat(self):self.assertNotEqual(military_event('Navy strike group conducts exercise')[1],'Combat & operations')
 def test_overseas_not_homeland(self):self.assertEqual(headline_regions('United States deploys troops in Iraq',{'United States':('NORTHCOM','united states'),'Iraq':('CENTCOM','iraq')}),['CENTCOM'])
 def test_no_invented_location(self):self.assertEqual(headline_regions('Naval forces conduct exercise',{}),[])
if __name__=='__main__':unittest.main()

class AggregatorTests(unittest.TestCase):
 def test_analysis_eligible_without_becoming_confirmed_action(self):
  from briefing import newsworthiness
  title='Russia could deploy troops next year'
  self.assertEqual(military_event(title)[0],0)
  self.assertGreater(newsworthiness(title,'Research')[0],0)
  self.assertEqual(newsworthiness(title,'Research')[1],'Analysis & research')
 def test_relevant_development_without_country(self):
  from briefing import newsworthiness
  self.assertGreater(newsworthiness('New drone procurement strategy announced','Official')[0],0)
 def test_routine_personnel_excluded(self):
  from briefing import newsworthiness
  self.assertEqual(newsworthiness('Kenney retires after 30 years of military service')[0],0)
 def test_unrelated_security_not_action(self):
  from briefing import newsworthiness
  self.assertEqual(newsworthiness('Celebrity announces new film')[0],0)

class USMilitaryTests(unittest.TestCase):
 def test_us_exercise(self):
  from briefing import us_military
  self.assertTrue(us_military('U.S. Army announces upcoming Pacific exercise'))
 def test_foreign_acquisition_is_not_us(self):
  from briefing import us_military
  self.assertFalse(us_military('China buys new fighter aircraft','Defense News'))
 def test_doctrine_from_army_journal(self):
  from briefing import us_military
  self.assertTrue(us_military('New tactics for brigade combat teams','Military Review & Army journals'))
 def test_dvids_port_visit_excluded(self):
  from briefing import newsworthiness
  self.assertEqual(newsworthiness('USS Example strengthens partnerships during port visit','Official','DVIDS')[0],0)
 def test_dvids_deployment_allowed(self):
  from briefing import newsworthiness
  self.assertGreater(newsworthiness('Army deploys missile defense battery to Poland','Official','DVIDS')[0],0)
