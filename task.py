## Importing libraries and files
from crewai import Task

from agents import financial_analyst, verifier, risk_assessor
from tools import search_tool, FinancialDocumentTool

## Creating a structured financial document analysis task
analyze_financial_document = Task(
    description="""Analyze the financial document to answer the user query: {query}

    SYSTEM INSTRUCTIONS:
    - You MUST read the financial document using the FinancialDocumentTool
    - Extract all relevant financial data, metrics, and key information
    - Identify entities (companies, people, financial instruments)
    - Extract all numerical data and create a structured table
    - Identify key findings and insights
    - Calculate a risk score (0-100) based on financial indicators
    - Extract all dates mentioned in the document
    - Base your analysis ONLY on the actual document content

    USER QUERY: {query}""",

    expected_output="""You MUST return a valid JSON object with exactly these fields:
    {
        "summary": "Brief 2-3 sentence summary of the document and analysis",
        "entities": ["List of companies, people, financial instruments mentioned"],
        "numerical_table": [
            {"metric": "metric_name", "value": "value", "unit": "currency/percentage/etc"}
        ],
        "key_findings": ["List of 3-5 key insights from the analysis"],
        "risk_score": 75,
        "extracted_dates": ["List of all dates found in format YYYY-MM-DD"]
    }

    CRITICAL: Return ONLY valid JSON. No additional text, explanations, or formatting.""",

    agent=financial_analyst,
    tools=[FinancialDocumentTool()],
    async_execution=False,
)

## Creating a structured verification task
verification = Task(
    description="""Verify the financial document and extract metadata for query: {query}

    SYSTEM INSTRUCTIONS:
    - Read and analyze the document structure and content
    - Verify if it's a legitimate financial document
    - Extract document metadata and key entities
    - Identify document type and financial context
    - Provide verification status and confidence level

    USER QUERY: {query}""",

    expected_output="""You MUST return a valid JSON object with exactly these fields:
    {
        "verification_status": "verified/unverified/partial",
        "document_type": "financial_statement/annual_report/earnings_report/other",
        "confidence_level": 85,
        "entities": ["List of companies, people, financial instruments"],
        "summary": "Brief summary of document content and verification",
        "key_findings": ["List of key verification findings"],
        "extracted_dates": ["List of dates in YYYY-MM-DD format"]
    }

    CRITICAL: Return ONLY valid JSON. No additional text, explanations, or formatting.""",

    agent=verifier,
    tools=[FinancialDocumentTool()],
    async_execution=False,
)

## Creating a structured risk assessment task
risk_assessment = Task(
    description="""Perform comprehensive risk assessment of the financial document for query: {query}

    SYSTEM INSTRUCTIONS:
    - Analyze financial metrics and ratios for risk indicators
    - Assess market risk, credit risk, operational risk, and liquidity risk
    - Calculate quantitative risk scores (0-100 scale)
    - Identify specific risk factors and mitigation strategies
    - Base assessment on actual financial data from the document
    - Provide evidence-based risk recommendations

    USER QUERY: {query}""",

    expected_output="""You MUST return a valid JSON object with exactly these fields:
    {
        "overall_risk_score": 65,
        "risk_categories": {
            "market_risk": 70,
            "credit_risk": 45,
            "operational_risk": 60,
            "liquidity_risk": 55
        },
        "risk_factors": ["List of specific identified risk factors"],
        "mitigation_strategies": ["List of recommended risk mitigation approaches"],
        "summary": "Brief summary of overall risk assessment",
        "key_findings": ["List of key risk-related findings"],
        "extracted_dates": ["List of relevant dates in YYYY-MM-DD format"]
    }

    CRITICAL: Return ONLY valid JSON. No additional text, explanations, or formatting.""",

    agent=risk_assessor,
    tools=[FinancialDocumentTool()],
    async_execution=False,
)