from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
import os
import json
from datetime import datetime
import uuid
import traceback

# Set up Flask application
app = Flask(__name__)
app.config["SECRET_KEY"] = os.urandom(24)

# Login manager setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User model for authentication
class User(UserMixin):
    def __init__(self, id):
        self.id = id

# Hardcoded admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin"

# Use absolute paths for better reliability
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTRUCTIONS_DIR = os.path.join(BASE_DIR, "bot", "instructions")
ACTIVE_INSTRUCTION_FILE = os.path.join(BASE_DIR, "bot", "instruction.txt")

print(f"Using paths:")
print(f"- Base directory: {BASE_DIR}")
print(f"- Instructions directory: {INSTRUCTIONS_DIR}")
print(f"- Active instruction file: {ACTIVE_INSTRUCTION_FILE}")

# Create directories if they don't exist
os.makedirs(INSTRUCTIONS_DIR, exist_ok=True)
os.makedirs(os.path.dirname(ACTIVE_INSTRUCTION_FILE), exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    if user_id == "admin":
        return User(user_id)
    return None

# Helper functions
def get_all_instructions():
    instructions = []
    if os.path.exists(INSTRUCTIONS_DIR):
        for filename in os.listdir(INSTRUCTIONS_DIR):
            if filename.endswith('.json'):
                try:
                    with open(os.path.join(INSTRUCTIONS_DIR, filename), 'r', encoding='utf-8') as file:
                        instruction = json.load(file)
                        instructions.append(instruction)
                except Exception as e:
                    print(f"Error loading instruction {filename}: {str(e)}")
    
    # Sort by updated_at date (newest first)
    instructions.sort(key=lambda x: x.get('updated_at', ''), reverse=True)
    return instructions

def save_instruction(instruction_data):
    try:
        instruction_id = instruction_data.get('id', str(uuid.uuid4()))
        instruction_data['id'] = instruction_id
        
        # Set timestamp if not present
        if 'created_at' not in instruction_data:
            instruction_data['created_at'] = datetime.now().isoformat()
        instruction_data['updated_at'] = datetime.now().isoformat()
        
        # Save to file
        json_path = os.path.join(INSTRUCTIONS_DIR, f"{instruction_id}.json")
        with open(json_path, 'w', encoding='utf-8') as file:
            json.dump(instruction_data, file, indent=2)
        
        print(f"Saved instruction to: {json_path}")
        
        # If this is active, update the main instruction file and deactivate all others
        if instruction_data.get('is_active', False):
            for other_instruction in get_all_instructions():
                if other_instruction['id'] != instruction_id and other_instruction.get('is_active', False):
                    other_instruction['is_active'] = False
                    save_instruction(other_instruction)
            
            with open(ACTIVE_INSTRUCTION_FILE, 'w', encoding='utf-8') as file:
                file.write(instruction_data['content'])
                
            print(f"Updated active instruction file: {ACTIVE_INSTRUCTION_FILE}")
            print(f"Content: {instruction_data['content'][:50]}...")
        
        return instruction_id
    except Exception as e:
        print(f"Error saving instruction: {str(e)}")
        traceback.print_exc()
        return None

def get_instruction(instruction_id):
    try:
        with open(os.path.join(INSTRUCTIONS_DIR, f"{instruction_id}.json"), 'r', encoding='utf-8') as file:
            return json.load(file)
    except Exception as e:
        print(f"Error getting instruction {instruction_id}: {str(e)}")
        return None

def delete_instruction(instruction_id):
    file_path = os.path.join(INSTRUCTIONS_DIR, f"{instruction_id}.json")
    instruction = get_instruction(instruction_id)
    
    if instruction and instruction.get('is_active', False):
        return False, "Cannot delete active instruction. Please activate another instruction first."
    
    if os.path.exists(file_path):
        os.remove(file_path)
        return True, "Instruction deleted successfully"
    return False, "Instruction not found"

def activate_instruction(instruction_id):
    try:
        instruction = get_instruction(instruction_id)
        if not instruction:
            return False, "Instruction not found"
        
        print(f"Activating instruction: {instruction['title']} (ID: {instruction_id})")
        
        # Deactivate all instructions
        for other_instruction in get_all_instructions():
            if other_instruction.get('is_active', False):
                other_instruction['is_active'] = False
                save_instruction(other_instruction)
        
        # Activate this instruction
        instruction['is_active'] = True
        save_instruction(instruction)
        
        # Update the main instruction file
        with open(ACTIVE_INSTRUCTION_FILE, 'w', encoding='utf-8') as file:
            file.write(instruction['content'])
        
        print(f"Updated instruction.txt with content: {instruction['content'][:50]}...")
        
        return True, "Instruction activated successfully"
    except Exception as e:
        print(f"Error activating instruction: {str(e)}")
        traceback.print_exc()
        return False, f"Error: {str(e)}"

# Routes
@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            user = User("admin")
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    instructions = get_all_instructions()
    return render_template('dashboard.html', instructions=instructions)

@app.route('/api/instructions', methods=['GET'])
@login_required
def api_get_instructions():
    return jsonify(get_all_instructions())

@app.route('/api/instructions/<instruction_id>', methods=['GET'])
@login_required
def api_get_instruction(instruction_id):
    instruction = get_instruction(instruction_id)
    if instruction:
        return jsonify(instruction)
    return jsonify({"error": "Instruction not found"}), 404

@app.route('/api/instructions/add', methods=['POST'])
@login_required
def api_add_instruction():
    data = request.json
    instruction_id = save_instruction(data)
    if instruction_id:
        return jsonify({"success": True, "id": instruction_id})
    return jsonify({"success": False, "message": "Failed to save instruction"}), 500

@app.route('/api/instructions/<instruction_id>', methods=['PUT'])
@login_required
def api_update_instruction(instruction_id):
    data = request.json
    data['id'] = instruction_id
    result = save_instruction(data)
    if result:
        return jsonify({"success": True})
    return jsonify({"success": False, "message": "Failed to update instruction"}), 500

@app.route('/api/instructions/<instruction_id>', methods=['DELETE'])
@login_required
def api_delete_instruction(instruction_id):
    success, message = delete_instruction(instruction_id)
    return jsonify({"success": success, "message": message})

@app.route('/api/instructions/<instruction_id>/activate', methods=['POST'])
@login_required
def api_activate_instruction(instruction_id):
    success, message = activate_instruction(instruction_id)
    return jsonify({"success": success, "message": message})

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/check-paths')
def check_paths():
    """Diagnostic endpoint to verify path settings"""
    instruction_txt_exists = os.path.exists(ACTIVE_INSTRUCTION_FILE)
    instructions_dir_exists = os.path.exists(INSTRUCTIONS_DIR)
    
    if instruction_txt_exists:
        with open(ACTIVE_INSTRUCTION_FILE, 'r') as f:
            current_content = f.read()
    else:
        current_content = "File doesn't exist"
    
    return jsonify({
        "base_dir": BASE_DIR,
        "instructions_dir": INSTRUCTIONS_DIR,
        "instructions_dir_exists": instructions_dir_exists,
        "active_instruction_file": ACTIVE_INSTRUCTION_FILE,
        "instruction_txt_exists": instruction_txt_exists,
        "current_content": current_content,
        "files_in_instructions_dir": os.listdir(INSTRUCTIONS_DIR) if instructions_dir_exists else []
    })

if __name__ == '__main__':
    # Make sure instruction.txt exists
    if not os.path.exists(ACTIVE_INSTRUCTION_FILE):
        with open(ACTIVE_INSTRUCTION_FILE, 'w') as f:
            f.write("You are Siya, a helpful WhatsApp bot for alumni assistance.")
        print(f"Created instruction.txt with default content")
    
    # Initialize the first instruction if none exists
    instructions = get_all_instructions()
    if not instructions:
        print("No instructions found, creating default instruction")
        default_instruction = {
            "title": "Default Bot Instruction",
            "content": "You are Siya, a helpful WhatsApp bot for alumni assistance.",
            "is_active": True
        }
        save_instruction(default_instruction)
    
    # Use port 2042 instead of default port
    app.run(host='0.0.0.0', port=2042, debug=False)