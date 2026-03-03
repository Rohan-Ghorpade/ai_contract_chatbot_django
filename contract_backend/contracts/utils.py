import json
import os
from datetime import datetime, date
from django.conf import settings

def read_json_file(file_path, default_value=None):
    """Read data from JSON file"""
    try:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:
                    return default_value if default_value is not None else []
                return json.loads(content)
        return default_value if default_value is not None else []
    except Exception as e:
        print(f"❌ Error reading {file_path}: {str(e)}")
        return default_value if default_value is not None else []

def write_json_file(file_path, data):
    """Write data to JSON file"""
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        print(f"✅ Successfully wrote to {os.path.basename(file_path)}")
        return True
    except Exception as e:
        print(f"❌ Error writing to {file_path}: {str(e)}")
        return False

def check_contract_status(contract):
    """Check and update contract status based on end date"""
    try:
        end_date = datetime.strptime(contract['end_date'], '%Y-%m-%d').date()
        today = date.today()
        days_remaining = (end_date - today).days
        
        if days_remaining < 0:
            contract['status'] = 'expired'
        elif days_remaining <= 30:
            contract['status'] = 'expiring'
        else:
            contract['status'] = 'active'
    except Exception as e:
        print(f"Error checking status: {e}")
        contract['status'] = 'unknown'
    
    return contract

def format_inr(amount):
    """Format amount in INR currency"""
    if not amount or amount == 0:
        return 'Not specified'
    
    try:
        # Format as Indian currency
        amount_str = f"₹{amount:,.0f}"
        return amount_str
    except:
        return 'Not specified'

def initialize_data_files():
    """Initialize JSON files if they don't exist"""
    contracts_file = settings.CONTRACTS_FILE
    chat_file = settings.CHAT_HISTORY_FILE
    
    # Initialize contracts.json
    if not os.path.exists(contracts_file):
        write_json_file(contracts_file, [])
        print(f"✅ Created {contracts_file}")
    
    # Initialize chat_history.json
    if not os.path.exists(chat_file):
        write_json_file(chat_file, {})
        print(f"✅ Created {chat_file}")