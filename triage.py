import uuid # for generating unique identifiers
import time # for time-related functions
import json # for database
import os # for file handling
import datetime # for timestamps

class Patient:
    def __init__(self, name, age, heart_rate, pain_level, patient_id=None, status="Waiting", time_arrived=None, time_treated=None):
        self.name = name
        self.age = age
        self.heart_rate = heart_rate
        self.pain_level = pain_level
        
        if patient_id:
            self.patient_id = patient_id
        else:
            self.patient_id = str(uuid.uuid4())[:6].upper() 
            
        self.status = status
        self.priority_score = self.calculate_score() # priority score determines order in waiting room
        
        if time_arrived:
            self.time_arrived = time_arrived
        else: 
            self.time_arrived = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") # timestamp for when patient arrives
            
        self.time_treated = time_treated
        if status == "Treated" and self.time_treated is None:
            self.time_treated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") 

    def calculate_score(self):
        score = 0
        score += (self.pain_level * 10) # pain will be assessed out of a max of 10
        hr_diff = abs(80 - self.heart_rate) # average heart rate of 80 bpm negated to determine severity of injury
        score += (hr_diff * 1.5) 
        score += (self.age * 0.3) # elderly patients may require more urgent care
        return round(score, 2)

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
            except json.JSONDecodeError: # AI assistant within VS Code helped with this part
                print("[!] Database file is corrupted or empty.")
    
    def save_data(self): # Saves the current state of the registry to a JSON file
        print(f"\n[*] Saving data to '{self.filename}'...")
        export_data = {}
        for p_id, p in self.registry.items():
            export_data[p_id] = p.to_dict()

        with open(self.filename, "w") as file:
            json.dump(export_data, file, indent=4)

        print(f"[*] Data saved successfully.")
    
    def register_patient(self):
        print("\n--- Register New Patient ---")
        try:
            name = input("Enter Patient Full Name: ")
            age = int(input("Enter Patient Age: "))
            hr = int(input("Enter Heart Rate (BPM): "))
            pain = int(input("Enter Pain Level (1-10): "))
            
            new_patient = Patient(name, age, hr, pain)
            self.registry[new_patient.patient_id] = new_patient
            self.add_to_triage(new_patient.patient_id)
            print(f"\n[*] Registered! ID: {new_patient.patient_id}")
        except ValueError:
            print("\n[!] Invalid input. Please enter numbers for Age, HR, and Pain.")

    def add_to_triage(self, patient_id):
        new_score = self.registry[patient_id].priority_score
        inserted = False
        
        for i in range(len(self.triage_queue)):
            current_id = self.triage_queue[i]
            if new_score > self.registry[current_id].priority_score:
                self.triage_queue.insert(i, patient_id)
                inserted = True
                break
                
        if not inserted:
            self.triage_queue.append(patient_id)

    def treat_next_patient(self):
        print("\n--- Treating Patient ---")
        if not self.triage_queue:
            print("The waiting room is empty.")
            return

        patient_to_treat_id = self.triage_queue.pop(0)
        patient = self.registry[patient_to_treat_id]
        
        patient.status = "Treated"
        patient.time_treated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Calculate Wait Time
        fmt = "%Y-%m-%d %H:%M:%S"
        t1 = datetime.datetime.strptime(patient.time_arrived, fmt)
        t2 = datetime.datetime.strptime(patient.time_treated, fmt)
        wait_time = t2 - t1
        
        print(f"Doctor is now seeing: {patient.name} (ID: {patient.patient_id})")
        print(f"Condition Score: {patient.priority_score}")
        print(f"Time Arrived: {patient.time_arrived}")
        print(f"Time Treated: {patient.time_treated}")
        print(f"--> Total Wait Time: {wait_time}")

    def search_registry(self):
        print("\n--- Search Patient Records ---")
        search_term = input("Enter 6-character Patient ID or Last Name: ").strip().upper()
              
        # METHOD 1: O(1) Constant Time Lookup by ID (Dictionary Key)
        if len(search_term) == 6 and search_term in self.registry:
            patient = self.registry[search_term]
            print("\n[RECORD FOUND BY ID]")
            self._print_medical_record(patient)
            return

        # METHOD 2: O(n) Linear Search by Name
        # Because names are not the "Keys" in our dictionary, we must iterate 
        # through every single record to see if the name matches.
        found_patients = []
        for p_id, patient in self.registry.items():
            # Check if the search string is anywhere in their name
            if search_term in patient.name.upper():
                found_patients.append(patient)
                  
        if found_patients:
            print(f"\n[FOUND {len(found_patients)} RECORD(S) MATCHING NAME]")
            for p in found_patients:
                self._print_medical_record(p)
        else:
            print(f"\n[ERROR] No patient found matching: {search_term}")

    def _print_medical_record(self, patient):
        print("-" * 25)
        print(f"ID: {patient.patient_id}")
        print(f"Name: {patient.name} | Age: {patient.age}")
        print(f"Vitals -> HR: {patient.heart_rate} | Pain: {patient.pain_level}/10")
        print(f"Status: {patient.status}")
        print(f"Arrived: {patient.time_arrived}")
        if patient.time_treated:
            print(f"Treated: {patient.time_treated}")
        print("-" * 25)

    def display_waiting_room(self):
        print("\n--- Current Waiting Room (Priority Order) ---")
        if not self.triage_queue:
            print("Empty.")
            return
                  
        for index, p_id in enumerate(self.triage_queue):
            patient = self.registry[p_id]
            print(f"{index + 1}. {patient.display_info()}")


def main():
    er_system = ERTriageSystem()

    while True:
        print("\n" + "="*35)
        print("   PULSE PRIORITY ER SYSTEM")
        print("="*35)
        print("1. Register New Patient")
        print("2. Treat Next Patient")
        print("3. View Waiting Room")
        print("4. Search Patient History")
        print("5. Exit & Save System")
        
        choice = input("Enter choice (1-5): ")
        
        if choice == '1':
            er_system.register_patient()
        elif choice == '2':
            er_system.treat_next_patient()
        elif choice == '3':
            er_system.display_waiting_room()
        elif choice == '4':
            er_system.search_registry()
        elif choice == '5':
            print("\nShutting down system...")
            er_system.save_data()
            print("Goodbye.")
            time.sleep(1)
            break
        else:
            print("Invalid selection. Please try again.")

if __name__ == "__main__":
    main()