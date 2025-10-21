# Property Management Chatbot

A sophisticated AI-powered property management assistant that allows users to query their property, expense, and income data using natural language. The system provides both API and terminal-based interfaces, with a modern Streamlit frontend for the API version.


## Project Structure

```
property_management_chatbot/
├── main_api.py              # FastAPI backend server
├── main_terminal.py         # Terminal-based interface
├── streamlit_demo.py        # Streamlit frontend
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
├── db/                     # Database connection module
│   ├── __init__.py
│   └── connection.py       # PostgreSQL connection handler
├── tools/                  # Custom tools and utilities
│   ├── __init__.py
│   ├── execute_query_tool.py
│   ├── get_schema_tool.py
│   ├── get_list_of_tables.py
│   ├── get_rag_examples_tool.py  # RAG functionality commented out
│   └── user_key_tool.py
├── all_agents/             # Agent implementations
│   ├── __init__.py
│   ├── text_to_sql_agent.py
│   └── insight_agent.py
├── handoffs/               # Agent handoff functionality
│   ├── __init__.py
│   └── insight_handoff.py
├── schemas/                # Database schema definitions
│   └── property_schema.json
├── logs/                   # Application logs
└── data/                   # Data files and resources
```


## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd property_management_chatbot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Ensure your PostgreSQL database is running and accessible with the provided credentials.

## Usage

### API with Streamlit Frontend

1. Start the FastAPI backend:
```bash
python main_api.py
```

2. In a separate terminal, start the Streamlit frontend:
```bash
streamlit run streamlit_demo.py
```

3. Access the web interface at `http://localhost:8501`

### Terminal Interface

Run the terminal-based version:
```bash
python main_terminal.py
```

## API Endpoints

- `GET /`: Root endpoint
- `GET /health`: Health check endpoint
- `POST /chat`: Main chat endpoint
- `POST /chat/stream`: Streaming chat endpoint
- `POST /insights`: Financial insights endpoint
- `GET /sessions/{session_id}`: Get session information
- `DELETE /sessions/{session_id}`: Delete a session
- `GET /sessions`: List all sessions

## Example Queries

The chatbot can handle various property management queries:

### Properties
- "Show me all my properties"
- "What is the current value of my properties?"
- "Show me properties with their purchase prices and current values"

### Expenses
- "What are my total monthly expenses?"
- "Show me expenses by category"
- "What are my essential expenses?"
- "What is my debt payment total?"

### Income
- "What is my monthly income from rentals?"
- "Show me income by frequency"
- "What is my total recurring income?"

### Financial Analysis
- "What is my net cash flow?"
- "Analyze my financial data and provide insights"
- "Show me my cash flow trends"

### Tenants
- "Show me my tenants"
- "Which properties have tenants?"

## Features in Detail

### Multi-Agent Architecture
- **Text-to-SQL Agent**: Converts natural language to SQL queries
- **Insight Agent**: Provides financial analysis and recommendations
- **Handoff System**: Routes queries to appropriate agents

### Context Management
- Maintains conversation context for follow-up questions
- User identification and property association
- Session-based conversation history

### Data Processing
- Converts natural language queries to PostgreSQL SQL
- Handles property management data securely
- Provides insights through specialized agents

### User Interface
- Modern Streamlit-based web interface
- Real-time chat experience
- Session management
- Example queries
- User identification options

## Security

- CORS middleware for API security
- Session-based authentication
- Secure handling of property data
- API key management
- Database connection security

## Logging

The system includes comprehensive logging:
- API requests and responses
- Terminal interactions
- Error tracking
- Performance metrics
- Database operations

## Celery Task

Steps to run celery task
-  celery -A app.worker worker -l info

