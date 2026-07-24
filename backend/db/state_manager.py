import os
import json
from uuid import uuid4
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

STATE_DIR = "/home/decoders/Documents/fersa/backend/data/states"

class StateManager:
    def __init__(self):
        if not os.path.exists(STATE_DIR):
            os.makedirs(STATE_DIR)

    def create_state(self, initial_data: Dict[str, Any]) -> str:
        state_id = str(uuid4())
        state_file = os.path.join(STATE_DIR, f"{state_id}.json")
        
        state_data = {
            "state_id": state_id,
            "created_at": datetime.utcnow().isoformat(),
            "last_updated": datetime.utcnow().isoformat(),
            "data": initial_data,
            "history": []
        }
        
        with open(state_file, "w") as f:
            json.dump(state_data, f, indent=2)
            
        return state_id

    def get_state(self, state_id: str) -> Optional[Dict[str, Any]]:
        state_file = os.path.join(STATE_DIR, f"{state_id}.json")
        if not os.path.exists(state_file):
            return None
            
        with open(state_file, "r") as f:
            return json.load(f)

    def update_state(self, state_id: str, new_data: Dict[str, Any], message: str = ""):
        state_file = os.path.join(STATE_DIR, f"{state_id}.json")
        if not os.path.exists(state_file):
            return
            
        with open(state_file, "r") as f:
            state_data = json.load(f)
            
        # Archive current data to history
        state_data["history"].append({
            "timestamp": state_data["last_updated"],
            "data": state_data["data"],
            "message": message
        })
        
        state_data["data"].update(new_data)
        state_data["last_updated"] = datetime.utcnow().isoformat()
        
        with open(state_file, "w") as f:
            json.dump(state_data, f, indent=2)

state_manager = StateManager()
