# Financial Document Analyzer

## Overview

A robust financial document analysis API built with CrewAI and FastAPI. This application processes PDF financial documents and provides structured analysis including risk assessment, document verification, and investment insights. The system uses multiple AI agents working together to deliver comprehensive financial analysis with deterministic JSON output.

## Bugs Fixed

During development, I encountered and resolved several critical issues:

### 1. Missing Dependencies
**Issue**: Required packages (crewai, fastapi, uvicorn) were not installed
**Fix**: Added proper dependency installation with specific version pinning for crewai==0.130.0

### 2. Incorrect Import Statements
**Issue**: `from crewai.agents import Agent` was causing import errors
**Fix**: Changed to `from crewai import Agent` as per the correct API

### 3. Undefined LLM Variable
**Issue**: Application crashed when ChatOpenAI was initialized without API key
**Fix**: Added proper API key checking and graceful fallback when OPENAI_API_KEY is not available

### 4. Tool Definition Problems
**Issue**: Tools were defined as functions instead of proper BaseTool classes
**Fix**: Converted FinancialDocumentTool to inherit from crewai.tools.BaseTool with correct _run method

### 5. Unprofessional Agent Prompts
**Issue**: Original prompts encouraged making up information and were inconsistent
**Fix**: Rewrote all agent prompts to be professional and enforce structured JSON output

### 6. Missing JSON Validation
**Issue**: No validation of AI responses, leading to inconsistent output formats
**Fix**: Implemented comprehensive Pydantic schemas with field validation and fallback responses

### 7. Poor Error Handling
**Issue**: Application would crash on invalid inputs with unclear error messages
**Fix**: Added global exception handlers, input validation, and structured error responses

### 8. Uvicorn Configuration Issues
**Issue**: Warning about reload parameter when passing app object directly
**Fix**: Changed to string module reference: `uvicorn.run("main:app", ...)`
## Setup Instructions

### 1. Create Virtual Environment
```bash
python -m venv financial-analyzer-env
```

### 2. Activate Virtual Environment
**Windows:**
```bash
financial-analyzer-env\Scripts\activate
```

**macOS/Linux:**
```bash
source financial-analyzer-env/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Copy the example environment file and add your API key:
```bash
cp .env.example .env
```

Then edit `.env` and add your OpenAI API key:
```env
OPENAI_API_KEY=your_openai_api_key_here
```

**Get your API key from**: https://platform.openai.com/api-keys

**Note**: The application will run in fallback mode if no API key is provided, but for full functionality, you need a valid OpenAI API key.

### 5. Create Data Directory
```bash
mkdir data
```

## Run Instructions

### Start the Application
```bash
python main.py
```

Or using uvicorn directly:
```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at:
- **Main API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Verify Installation
Check if the application is running:
```bash
curl http://localhost:8000/health
```

## API Documentation

### Main Analysis Endpoint

**POST** `/analyze`

Analyzes financial documents and provides structured investment insights.

#### Request Parameters
- `file` (required): PDF file to analyze (max 10MB)
- `query` (optional): Analysis query (default: "Analyze this financial document for investment insights")
- `analysis_type` (optional): Type of analysis - "analysis", "verification", or "risk" (default: "analysis")

#### Sample Request
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@financial_report.pdf" \
  -F "query=Analyze this quarterly report for investment opportunities" \
  -F "analysis_type=analysis"
```

#### Sample Response
```json
{
  "status": "success",
  "message": "Document analysis completed successfully",
  "data": {
    "query": "Analyze this quarterly report for investment opportunities",
    "analysis_type": "analysis",
    "result": {
      "summary": "Q3 2024 financial report shows strong revenue growth of 15% YoY with improved profit margins.",
      "entities": ["Apple Inc.", "Tim Cook", "iPhone", "Services Revenue"],
      "numerical_table": [
        {"metric": "Revenue", "value": "89.5", "unit": "billion USD"},
        {"metric": "Net Income", "value": "22.9", "unit": "billion USD"},
        {"metric": "EPS", "value": "1.46", "unit": "USD"}
      ],
      "key_findings": [
        "Services revenue reached record high of $22.3B",
        "iPhone sales declined 3% but margins improved",
        "Strong cash position of $162B provides flexibility",
        "R&D spending increased 8% focusing on AI initiatives"
      ],
      "risk_score": 25,
      "extracted_dates": ["2024-09-30", "2024-07-01", "2024-12-31"]
    },
    "file_processed": "financial_report.pdf",
    "file_size_bytes": 2048576,
    "request_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
  },
  "timestamp": "f1e2d3c4-b5a6-9870-fedc-ba0987654321"
}
```

### Additional Endpoints

#### Document Verification
**POST** `/verify`
- Verifies document authenticity and extracts metadata
- Same parameters as `/analyze` but with `analysis_type` automatically set to "verification"

#### Risk Assessment
**POST** `/risk-assessment`
- Performs comprehensive risk analysis
- Same parameters as `/analyze` but with `analysis_type` automatically set to "risk"

#### Health Check
**GET** `/health`
- Returns system status and component health
- No parameters required

### Error Responses

All endpoints return structured error responses:

```json
{
  "status": "error",
  "error_type": "validation_error|http_error|internal_server_error",
  "message": "Error description",
  "details": ["Detailed error information"],
  "timestamp": "unique-error-id"
}
```

### Response Schema

All successful analysis responses include:
- `summary`: Brief document summary (2-3 sentences)
- `entities`: List of companies, people, financial instruments mentioned
- `numerical_table`: Key financial metrics with values and units
- `key_findings`: 3-5 key insights from analysis
- `risk_score`: Numerical risk score (0-100 scale)
- `extracted_dates`: All dates found in YYYY-MM-DD format

## Technical Implementation

### Architecture
- **FastAPI**: REST API framework with automatic documentation
- **CrewAI**: Multi-agent AI system for financial analysis
- **Pydantic**: Data validation and serialization
- **OpenAI GPT**: Language model for document analysis (with fallback support)

### Key Features
- Deterministic JSON output with temperature=0
- Comprehensive input validation and error handling
- Request tracking with unique operation IDs
- Structured logging for debugging
- File size and type validation
- Graceful degradation when API keys are unavailable

### Development Notes
This project was developed as part of an internship assignment, focusing on debugging existing code, implementing robust error handling, and creating professional-grade API documentation. All bugs were systematically identified and resolved through careful code analysis and testing.