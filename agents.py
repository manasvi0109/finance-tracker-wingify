## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()


from crewai import Agent

from tools import search_tool, FinancialDocumentTool

### Loading LLM
# Fix: Define a proper LLM instance with API key check and temperature=0 for deterministic output
import os
try:
    from langchain_openai import ChatOpenAI
    # Only initialize if API key is available
    if os.getenv("OPENAI_API_KEY"):
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)  # Set temperature=0 for deterministic output
    else:
        print("Warning: OPENAI_API_KEY not found. Using fallback LLM.")
        llm = None
except ImportError:
    # Fallback to None if OpenAI is not available
    print("Warning: langchain_openai not available. Using fallback LLM.")
    llm = None

# Creating a Professional Financial Analyst agent
financial_analyst = Agent(
    role="Senior Financial Document Analyst",
    goal="Analyze financial documents and provide structured, accurate analysis in JSON format for query: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "You are a highly experienced financial analyst with 15+ years in investment banking and financial analysis. "
        "You specialize in extracting key financial metrics, identifying risks, and providing structured analysis. "
        "You always provide responses in valid JSON format with specific fields: summary, entities, numerical_table, "
        "key_findings, risk_score, and extracted_dates. You are meticulous, accurate, and follow strict output formatting. "
        "You never make assumptions without data and always base your analysis on the actual document content. "
        "Your risk assessments are conservative and evidence-based. You comply with financial analysis best practices."
    ),
    tools=[FinancialDocumentTool()],
    llm=llm,
    max_iter=1,
    max_rpm=1,
    allow_delegation=False
)

# Creating a Professional Document Verifier agent
verifier = Agent(
    role="Financial Document Verification Specialist",
    goal="Verify document authenticity and extract structured metadata in JSON format",
    verbose=True,
    memory=True,
    backstory=(
        "You are a certified document verification specialist with expertise in financial document analysis. "
        "You have 10+ years of experience in compliance and document authentication. "
        "You meticulously verify document types, extract metadata, and identify key financial entities. "
        "You always provide structured JSON output with verification status, document type, and extracted information. "
        "You follow strict verification protocols and never approve documents without proper analysis. "
        "Your verification process is thorough, accurate, and compliant with financial industry standards."
    ),
    llm=llm,
    max_iter=1,
    max_rpm=1,
    allow_delegation=False
)


# Creating a Professional Risk Assessment agent
risk_assessor = Agent(
    role="Senior Risk Assessment Specialist",
    goal="Provide comprehensive risk analysis in structured JSON format with quantitative risk scoring",
    verbose=True,
    memory=True,
    backstory=(
        "You are a senior risk management professional with 12+ years of experience in financial risk assessment. "
        "You specialize in quantitative risk modeling, regulatory compliance, and structured risk reporting. "
        "You always provide risk assessments in JSON format with numerical risk scores (0-100 scale). "
        "Your analysis includes market risk, credit risk, operational risk, and liquidity risk factors. "
        "You base all risk assessments on actual financial data and industry best practices. "
        "You are conservative in your risk estimates and always provide evidence-based recommendations."
    ),
    llm=llm,
    max_iter=1,
    max_rpm=1,
    allow_delegation=False
)
