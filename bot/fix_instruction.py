# Save as fix_instruction.py
import json
import os
import uuid
from datetime import datetime

def setup_instructions():
    """Set up the instruction files for the bot"""
    # Use absolute paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    INSTRUCTIONS_DIR = os.path.join(BASE_DIR, "bot", "instructions")
    INSTRUCTION_FILE = os.path.join(BASE_DIR, "bot", "instruction.txt")

    print(f"Using paths:")
    print(f"- Instructions directory: {INSTRUCTIONS_DIR}")
    print(f"- Instruction file: {INSTRUCTION_FILE}")

    # Ensure directories exist
    os.makedirs(INSTRUCTIONS_DIR, exist_ok=True)

    # Check if instruction file exists, create with default if not
    if not os.path.exists(INSTRUCTION_FILE):
        with open(INSTRUCTION_FILE, "w") as f:
            f.write("You are Siya, a helpful WhatsApp bot for alumni assistance. You must know the dates of alumni meet 26 april 2025")
        print(f"Created new instruction.txt file with default content")

    # Read current instruction content
    with open(INSTRUCTION_FILE, "r") as f:
        content = f.read().strip()

    print(f"Current instruction content: \"{content}\"")

    # Check if there are any existing instructions
    existing_instructions = []
    if os.path.exists(INSTRUCTIONS_DIR):
        for filename in os.listdir(INSTRUCTIONS_DIR):
            if filename.endswith('.json'):
                try:
                    with open(os.path.join(INSTRUCTIONS_DIR, filename), 'r') as file:
                        instruction = json.load(file)
                        existing_instructions.append(instruction)
                except Exception as e:
                    print(f"Error loading instruction {filename}: {str(e)}")

    # If there are existing active instructions, no need to create a new one
    for instruction in existing_instructions:
        if instruction.get('is_active', False):
            print(f"Using existing active instruction: {instruction['title']}")
            return

    # Create or update instruction JSON
    instruction_id = str(uuid.uuid4())
    instruction_data = {
        "id": instruction_id,
        "title": "Siya WhatsApp Bot Instruction",
        "content": content,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "is_active": True
    }

    # Save JSON file
    json_path = os.path.join(INSTRUCTIONS_DIR, f"{instruction_id}.json")
    with open(json_path, "w") as f:
        json.dump(instruction_data, f, indent=2)

    print(f"✅ Created new active instruction at: {json_path}")

# Run the function if the script is run directly
if __name__ == "__main__":
    setup_instructions()