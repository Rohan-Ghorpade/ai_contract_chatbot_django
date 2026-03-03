# Contract Management System - Django Backend

## Prerequisites
- Python 3.8+
- Node.js 16+
- Ollama with llama2:7b model

## Backend Setup (Django)

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Initialize Django:
```bash
python manage.py migrate
```

4. Create data directory (automatic on first run):
```bash
mkdir -p data
```

5. Run Django server:
```bash
python manage.py runserver 3000
```

Backend will run on: http://localhost:3000

## Frontend Setup (React)

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run development server:
```bash
npm run dev
```

Frontend will run on: http://localhost:5173

## Ollama Setup

1. Install Ollama from: https://ollama.ai

2. Pull llama2 model:
```bash
ollama pull llama2:7b
```

3. Start Ollama server:
```bash
ollama serve
```

## Usage

1. Open browser: http://localhost:5173
2. Add contracts using the "Add Contract" button
3. Chat with the AI assistant about your contracts
4. View alerts for expiring contracts

## API Endpoints

- GET /api/contracts - List all contracts
- POST /api/contracts - Create contract
- GET /api/contracts/:id - Get contract
- PUT /api/contracts/:id - Update contract
- DELETE /api/contracts/:id - Delete contract
- GET /api/alerts - Get alerts
- POST /api/search - Search contracts
- POST /api/chat - Chat with AI
- GET /api/chat/history/:id - Get chat history

## Data Storage

- Contracts: `data/contracts.json`
- Chat History: `data/chat_history.json`

Both files are automatically created on first run.