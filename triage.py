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
      self.time_arrived = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") # timestamp for when patient arrives
    if status == "Treated":
      self.time_treated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") # timestamp for when patient is treated

  def calculate_score(self):
    score = 0
    score += (self.pain_level * 10) # pain will be assessed out of a max of 10
    hr_diff = abs(80 - self.heart_rate) # average heart rate of 80 bpm negated to determine severity of injury
    score += (hr_diff * 1.5) 
    score += (self.age * 0.3) # elderly patients may require more urgent care
    return round (score, 2)

  def display_info(self):
    # Grabs just the Hour:Minute:Second from the timestamp for a cleaner display
        time_str = self.time_arrived[-8:] 
        return f"ID: {self.patient_id} | Name: {self.name} | Status: {self.status} | Arrived: {time_str} | Score: {self.priority_score}"

  def to_dict(self): # Converts the patient information to a dictionary
    return {
      "patient_id": self.patient_id,
      "name": self.name,
      "age": self.age,
      "heart_rate": self.heart_rate,
      "pain_level": self.pain_level,
      "status": self.status,
      "time_arrived": self.time_arrived,
      "time_treated": self.time_treated,
      "priority_score": self.priority_score
    }
  # ====================================================================================================================================================
class ERTriageSystem:
    def __init__(self, filename="patients_db.json"):
        self.filename = filename
        
        # DATA STRUCTURE 1: Hash Map
        self.registry = {} 
        
        # DATA STRUCTURE 2: List - Sorted Priority Queue
        self.triage_queue = [] 
        
        self.load_data()

    def load_data(self): # Reads from JSON and rebuilds the Data Structures
        
        if not os.path.exists(self.filename):
            print(f"[*] No existing database found. Creating '{self.filename}' on exit.")
            return

        with open(self.filename, "r") as file:
            try:
                data = json.load(file)
                for p_id, p_data in data.items():
                    patient = Patient(
                        name=p_data["name"],
                        age=p_data["age"],
                        heart_rate=p_data["heart_rate"],
                        pain_level=p_data["pain_level"],
                        patient_id=p_data["patient_id"],
                        status=p_data["status"],
                        time_arrived=p_data.get("time_arrived"),
                        time_treated=p_data.get("time_treated")
                    )
                    
                    self.registry[patient.patient_id] = patient
                    
                    if patient.status == "Waiting":
                        self.add_to_triage(patient.patient_id)
                        
                print(f"[*] Database loaded. {len(self.triage_queue)} patients in waiting room.")
            except json.JSONDecodeError:
                print("[!] Database file is corrupted or empty.")
