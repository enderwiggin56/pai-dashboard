import unittest
from topics import defense_topics
class TopicTests(unittest.TestCase):
 def test_multi_label(self):
  tags=defense_topics('Navy tests aircraft carrier drone capabilities')
  self.assertIn('Naval & Subsea',tags);self.assertIn('Airpower & Strike',tags)
 def test_cyber_and_electronic(self):
  for title in ['Cyberattacks target defense networks','Ransomware campaign investigated','GPS spoofing disrupts exercise','Salt Typhoon network intrusion']:
   self.assertIn('Electronic & Cyber Warfare',defense_topics(title))
 def test_air_defense_synonyms(self):
  for title in ['Patriot deliveries announced','Counter-UAS procurement expands','New missile defence program']:
   self.assertIn('Air & Missile Defense',defense_topics(title))
 def test_land_and_space(self):
  self.assertIn('Land Posture & Armor',defense_topics('Armoured brigade fields new howitzer'))
  self.assertIn('Space & Satellite',defense_topics('Orbital satellite constellation expands'))
 def test_no_incidental_word_fragments(self):
  self.assertEqual(defense_topics('Leadership workshop discusses tanking attendance'),[])
