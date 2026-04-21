import uuid # for generating unique identifiers
import time # for time-related functions
import json # for database
import os # for file handling
import datetime # for timestamps

class Patient:
  def __init__(self, name, age, heart_rate, pain_level, patient_id = None, status = "Waiting", time_arrived = None, time_treated = None):
    self.name = name
    self.age = age
    self.heart_rate = heart_rate
    self.pain_level = pain_level
    self.patient_id = str(uuid.uuid4())[:6].upper() 
    self.status = status
    self.priority_score = self.calculate_score() # priority score determines order in waiting room
    if time_arrived:
      self.time_arrived = time_arrived
    else: 
      self.time_arrived = datetime.datetime.now().isoformat() # timestamp for when patient arrives
    if status == "Treated":
      self.time_treated = datetime.datetime.now().isoformat() # timestamp for when patient is treated

  def calculate_score(self):
    score = 0
    score += (self.pain_level * 10) # pain will be assessed out of a max of 10
    hr_diff = abs(80 - self.heart_rate) # average heart rate of 80 bpm negated to determine severity of injury
    score += (hr_diff * 1.5) 
    score += (self.age * 0.3) # elderly patients may require more urgent care
    return round (score, 2)
