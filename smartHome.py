import time

# --- 1. KNOWLEDGE BASE (KB) ---
# Holds the current state of the environment.
# We add device states ('heater_on', 'ac_on') to the initial KB.
knowledge_base = {
    "motion": {"room1": True, "room2": False},
    "dark": {"room1": True, "room2": False},
    "light_on": {"room1": False, "room2": True}, # Light in room2 is on
    "cold": {"room1": True, "room2": False},
    "person_present": {"room1": True, "room2": False},
    "hot": {"room1": False, "room2": True}, # room2 is hot
    "windows_open": {"room1": False, "room2": False},
    
    # Device states (Actuators)
    "heater_on": {"room1": False, "room2": False},
    "ac_on": {"room1": False, "room2": False}
}

# --- LOGGING ---
# We will store all decisions the agent makes.
log_history = []

# --- 2. ACTION FUNCTIONS (Agent's Actuators) ---
# These functions modify the KB state.

def log_action(action_description):
    """A central function to log and print actions."""
    print(f"  [AGENT ACTION] -> {action_description}")
    log_history.append(action_description)

def turn_on(device, room, kb):
    """Turns a device ON in the knowledge base."""
    device_state = f"{device}_on"
    
    # Check if the device exists in the KB and is not already on
    if device_state in kb and not kb[device_state].get(room, False):
        kb[device_state][room] = True
        log_action(f"Turned ON {device} in {room}.")
    else:
      print(f"  [INFO] {device} in {room} is already ON.")

def turn_off(device, room, kb):
    """Turns a device OFF in the knowledge base."""
    device_state = f"{device}_on"
    
    # Check if the device exists in the KB and is not already off
    if device_state in kb and kb[device_state].get(room, True):
        kb[device_state][room] = False
        log_action(f"Turned OFF {device} in {room}.")
    else:
        print(f"  [INFO] {device} in {room} is already OFF.")

def send_alert(message, kb):
    """Sends an alert (logs it)."""
    log_action(f"ALERT: {message}")


# --- 3. RULE-BASED REASONING (Agent's Brain) ---
# This is the "forward chaining" logic.
# It reads the current KB state and decides on actions.

def agent_reasoning(kb):
    """
    Applies a set of IF-THEN rules based on the current
    state of the knowledge_base.
    """
    print("\n... Agent is reasoning ...")
    
    # --- Room 1 Rules ---
    
    # Rule 1: If motion is detected and it's dark, turn on the light.
    if kb['motion']['room1'] and kb['dark']['room1']:
        turn_on('light', 'room1', kb)

    # Rule 2: If no motion is detected and the light is on, turn it off.
    if not kb['motion']['room1'] and kb['light_on']['room1']:
        turn_off('light', 'room1', kb)

    # Rule 3: If it's cold and a person is present, turn on the heater.
    if kb['cold']['room1'] and kb['person_present']['room1']:
        turn_on('heater', 'room1', kb)

    # Rule 4: If it's NOT cold and the heater is on, turn it off (save energy).
    if not kb['cold']['room1'] and kb['heater_on']['room1']:
        turn_off('heater', 'room1', kb)

    # Rule 5  If it's hot and windows are open, send an alert.
    if kb['hot']['room1'] and kb['windows_open']['room1']:
        send_alert("Close windows in room1 to save energy!", kb)

    # --- Room 2 Rules ---

    # Rule 6 (from prompt): If no motion and light is on, turn it off.
    if not kb['motion']['room2'] and kb['light_on']['room2']:
        turn_off('light', 'room2', kb)

    # Rule 7 If it's hot and a person is present, turn on the AC.
    if kb['hot']['room2'] and kb['person_present']['room2']:
        turn_on('ac', 'room2', kb)

    # Rule 8  If it's not hot (or person leaves) and AC is on, turn it off.
    if (not kb['hot']['room2'] or not kb['person_present']['room2']) and kb['ac_on']['room2']:
        turn_off('ac', 'room2', kb)
        
    print("... Reasoning complete.")


# --- 4. ENVIRONMENT SIMULATOR ---
# This function simulates two things:
# 1. The laws of physics (e.g., heater on -> room not cold)
# 2. External events (e.g., a person enters or leaves)

def update_environment(kb, cycle):
    """
    Simulates changes in the environment, both as a reaction
    to agent actions and as independent events.
    """
    print("\n... Environment is updating ...")
    
    # --- 1. Simulate "Physics" (Reactions to Agent) ---
    for room in ['room1', 'room2']:
        # If light is on, it's no longer dark.
        if kb['light_on'][room]:
            if kb['dark'][room]:
                kb['dark'][room] = False
                print(f"  [ENV] {room} is no longer dark.")
        
        # If heater is on, it's no longer cold.
        if kb['heater_on'][room]:
            if kb['cold'][room]:
                kb['cold'][room] = False
                print(f"  [ENV] {room} is no longer cold.")
                
        # If AC is on, it's no longer hot.
        if kb['ac_on'][room]:
            if kb['hot'][room]:
                kb['hot'][room] = False
                print(f"  [ENV] {room} is no longer hot.")

    # --- 2. Simulate External Events (Dynamic Facts) ---
    # These are scripted events to test the agent's rules.
    
    if cycle == 2:
        # A person leaves room 1
        print("  [EVENT] A person has LEFT room1.")
        kb['person_present']['room1'] = False
        kb['motion']['room1'] = False # No more motion
        
    if cycle == 3:
        # It gets dark in room 2 (maybe clouds)
        print("  [EVENT] It suddenly got dark in room2.")
        kb['dark']['room2'] = True

    if cycle == 4:
        # A person enters room 2
        print("  [EVENT] A person has ENTERED room2.")
        kb['person_present']['room2'] = True
        kb['motion']['room2'] = True # Motion detected
        
    if cycle == 5:
        # The person in room1 opens the window (while it's still warm)
        print("  [EVENT] The window was opened in room1.")
        kb['windows_open']['room1'] = True
        # Let's also make it hot to trigger the alert rule
        kb['hot']['room1'] = True


def print_kb_state(kb, cycle):
    """Helper function to pretty-print the current KB state."""
    print(f"\n--- CYCLE {cycle} --- CURRENT STATE ---")
    for fact, locations in kb.items():
        print(f"  {fact.ljust(15)}: {locations}")
    print("---------------------------------")


# --- 5. SIMULATION LOOP ---

def main():
    """Runs the main agent simulation loop."""
    num_cycles = 7
    kb = knowledge_base
    
    for i in range(num_cycles):
        # 1. SENSE: Agent perceives the environment
        print_kb_state(kb, i)
        
        # 2. REASON: Agent applies rules to facts
        agent_reasoning(kb)
        
        # 3. ACT: Actions have been taken (modifying KB)
        
        # 4. ENVIRONMENT UPDATE: World changes
        update_environment(kb, i)
        
        time.sleep(2) # Pause for 2 seconds to make it readable
        
    print("\n--- SIMULATION COMPLETE ---")
    print("Final KB State:")
    print_kb_state(kb, 'FINAL')
    
    print("\n--- AGENT DECISION LOG ---")
    for log_entry in log_history:
        print(f"- {log_entry}")

if __name__ == "__main__":
    main()