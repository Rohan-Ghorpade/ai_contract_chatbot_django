from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from datetime import datetime, date
import requests

from .serializers import ContractSerializer, SearchSerializer, ChatSerializer
from .utils import (
    read_json_file, 
    write_json_file, 
    check_contract_status, 
    format_inr,
    initialize_data_files
)

# Initialize data files on startup
initialize_data_files()

@api_view(['GET'])
def index(request):
    """API index"""
    return Response({
        'message': 'Contract Management Chatbot API with Ollama (Django)',
        'status': 'running'
    })

@api_view(['GET', 'POST'])
def contracts_list(request):
    """Get all contracts or create new contract"""
    
    if request.method == 'GET':
        try:
            print('\n📥 GET /api/contracts called')
            contracts = read_json_file(settings.CONTRACTS_FILE, [])
            updated_contracts = [check_contract_status(c) for c in contracts]
            print(f'📊 Returning {len(contracts)} contracts')
            return Response({'contracts': updated_contracts})
        except Exception as e:
            print(f'❌ Error in GET /api/contracts: {str(e)}')
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    elif request.method == 'POST':
        try:
            print('\n📥 POST /api/contracts called')
            print(f'📦 Request data: {request.data}')
            
            serializer = ContractSerializer(data=request.data)
            if not serializer.is_valid():
                print(f'❌ Validation errors: {serializer.errors}')
                return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
            
            contracts = read_json_file(settings.CONTRACTS_FILE, [])
            print(f'📊 Current contracts count: {len(contracts)}')
            
            # Generate new ID
            new_id = max([c.get('id', 0) for c in contracts], default=0) + 1
            
            # Create new contract
            new_contract = {
                'id': new_id,
                'title': serializer.validated_data['title'],
                'company': serializer.validated_data['company'],
                'client_name': serializer.validated_data['client_name'],
                'contract_type': serializer.validated_data.get('contract_type', 'individual'),
                'start_date': serializer.validated_data['start_date'].strftime('%Y-%m-%d'),
                'end_date': serializer.validated_data['end_date'].strftime('%Y-%m-%d'),
                'salary': serializer.validated_data.get('salary'),
                'notes': serializer.validated_data.get('notes', ''),
                'created_at': datetime.now().isoformat(),
                'status': 'active'
            }
            
            print(f'📝 New contract to add: {new_contract}')
            
            # Check status
            contract_with_status = check_contract_status(new_contract)
            contracts.append(contract_with_status)
            
            print(f'📊 New contracts count: {len(contracts)}')
            
            # Save to file
            success = write_json_file(settings.CONTRACTS_FILE, contracts)
            
            if success:
                print('✅ Contract saved successfully!')
                return Response({
                    'message': 'Contract created successfully',
                    'contract': contract_with_status,
                    'success': True
                }, status=status.HTTP_201_CREATED)
            else:
                print('❌ Failed to save contract')
                return Response({'error': 'Failed to save contract'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                
        except Exception as e:
            print(f'❌ Error in POST /api/contracts: {str(e)}')
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET', 'PUT', 'DELETE'])
def contract_detail(request, contract_id):
    """Get, update or delete a specific contract"""
    
    try:
        contracts = read_json_file(settings.CONTRACTS_FILE, [])
        contract_index = next((i for i, c in enumerate(contracts) if c['id'] == contract_id), None)
        
        if contract_index is None:
            return Response({'error': 'Contract not found'}, status=status.HTTP_404_NOT_FOUND)
        
        if request.method == 'GET':
            contract = check_contract_status(contracts[contract_index])
            return Response({'contract': contract})
        
        elif request.method == 'PUT':
            serializer = ContractSerializer(data=request.data, partial=True)
            if not serializer.is_valid():
                return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
            
            # Update contract
            contracts[contract_index].update(serializer.validated_data)
            updated_contract = check_contract_status(contracts[contract_index])
            contracts[contract_index] = updated_contract
            
            write_json_file(settings.CONTRACTS_FILE, contracts)
            return Response({
                'message': 'Contract updated',
                'contract': updated_contract
            })
        
        elif request.method == 'DELETE':
            contracts.pop(contract_index)
            write_json_file(settings.CONTRACTS_FILE, contracts)
            return Response({'message': 'Contract deleted'})
            
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def search_contracts(request):
    """Search contracts"""
    try:
        serializer = SearchSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        
        contracts = read_json_file(settings.CONTRACTS_FILE, [])
        search_term = serializer.validated_data['query'].lower()
        
        results = [
            c for c in contracts
            if search_term in c.get('title', '').lower()
            or search_term in c.get('company', '').lower()
            or search_term in c.get('client_name', '').lower()
            or search_term in c.get('status', '').lower()
        ]
        
        return Response({'results': results, 'count': len(results)})
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def get_alerts(request):
    """Get contract alerts"""
    try:
        contracts = read_json_file(settings.CONTRACTS_FILE, [])
        alerts = []
        
        for contract in contracts:
            updated_contract = check_contract_status(contract)
            if updated_contract['status'] in ['expiring', 'expired']:
                end_date = datetime.strptime(contract['end_date'], '%Y-%m-%d').date()
                today = date.today()
                days_remaining = (end_date - today).days
                
                alerts.append({
                    'contract_id': contract['id'],
                    'title': contract['title'],
                    'company': contract['company'],
                    'end_date': contract['end_date'],
                    'days_remaining': days_remaining,
                    'status': updated_contract['status'],
                    'message': f"Contract '{contract['title']}' is {updated_contract['status']}"
                })
        
        return Response({'alerts': alerts, 'count': len(alerts)})
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def chat_with_ollama(request):
    """Chat with Ollama AI"""
    try:
        print('\n📥 POST /api/chat called')
        
        serializer = ChatSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        
        message = serializer.validated_data['message']
        chat_id = serializer.validated_data.get('chat_id')
        
        contracts = read_json_file(settings.CONTRACTS_FILE, [])
        
        # Create detailed context summary with salary information
        contract_summary = "You are a helpful contract management assistant. You have access to detailed contract information including salaries.\n\n"
        contract_summary += f"Current contracts in system (Total: {len(contracts)}):\n\n"
        
        for c in contracts:
            contract_summary += f"Contract ID: {c['id']}\n"
            contract_summary += f"  - Title/Position: {c['title']}\n"
            contract_summary += f"  - Company: {c['company']}\n"
            contract_summary += f"  - Client Name: {c['client_name']}\n"
            contract_summary += f"  - Contract Type: {c['contract_type']}\n"
            contract_summary += f"  - Status: {c.get('status', 'active')}\n"
            contract_summary += f"  - Start Date: {c['start_date']}\n"
            contract_summary += f"  - End Date: {c['end_date']}\n"
            contract_summary += f"  - Salary: {format_inr(c.get('salary'))}\n"
            if c.get('notes'):
                contract_summary += f"  - Notes: {c['notes']}\n"
            contract_summary += "\n"
        
        contract_summary += "\nInstructions:\n"
        contract_summary += "- When users ask about their salary, provide the exact amount from the contract data\n"
        contract_summary += "- Match users by their name (client_name) or position (title)\n"
        contract_summary += "- Be specific and include all relevant details like salary, dates, and status\n"
        contract_summary += "- If asked about status, mention days remaining for expiring contracts\n"
        contract_summary += "- Be conversational, friendly, and helpful\n"
        contract_summary += "- Always include salary amounts when discussing contracts\n"
        contract_summary += "- Format responses clearly with contract details\n\n"
        
        print('🤖 Calling Ollama API...')
        
        # Call Ollama API
        ollama_response = requests.post(
            'http://localhost:11434/api/chat',
            json={
                'model': 'llama2:7b',
                'messages': [
                    {'role': 'system', 'content': contract_summary},
                    {'role': 'user', 'content': message}
                ],
                'stream': False
            },
            headers={'Content-Type': 'application/json'}
        )
        
        if not ollama_response.ok:
            raise Exception('Ollama API error. Make sure Ollama is running with: ollama serve')
        
        ollama_data = ollama_response.json()
        bot_response = ollama_data['message']['content']
        print('✅ Ollama response received')
        
        # Save chat history
        chat_history = read_json_file(settings.CHAT_HISTORY_FILE, {})
        current_chat_id = chat_id or str(int(datetime.now().timestamp() * 1000))
        
        if current_chat_id not in chat_history:
            chat_history[current_chat_id] = []
        
        chat_history[current_chat_id].append({
            'timestamp': datetime.now().isoformat(),
            'user': message,
            'bot': bot_response
        })
        
        write_json_file(settings.CHAT_HISTORY_FILE, chat_history)
        
        return Response({
            'response': bot_response,
            'chat_id': current_chat_id,
            'timestamp': datetime.now().isoformat()
        })
        
    except requests.exceptions.RequestException as e:
        print(f'❌ Ollama Error: {str(e)}')
        return Response({
            'error': 'Error communicating with Ollama. Make sure Ollama is running with: ollama serve',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    except Exception as e:
        print(f'❌ Error: {str(e)}')
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def get_chat_history(request, chat_id):
    """Get chat history for a specific chat ID"""
    try:
        chat_history = read_json_file(settings.CHAT_HISTORY_FILE, {})
        history = chat_history.get(chat_id)
        
        if not history:
            return Response({'error': 'Chat history not found'}, status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            'chat_id': chat_id,
            'messages': history
        })
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)