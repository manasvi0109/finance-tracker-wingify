"""
JSON validation utilities for financial document analysis
"""
import json
import re
from typing import Dict, Any, List, Union
from pydantic import BaseModel, Field, validator
from datetime import datetime


class FinancialAnalysisSchema(BaseModel):
    """Schema for financial analysis JSON output"""
    summary: str = Field(..., min_length=10, max_length=500)
    entities: List[str] = Field(..., min_items=0)
    numerical_table: List[Dict[str, str]] = Field(..., min_items=0)
    key_findings: List[str] = Field(..., min_items=1, max_items=10)
    risk_score: int = Field(..., ge=0, le=100)
    extracted_dates: List[str] = Field(..., min_items=0)
    
    @validator('extracted_dates')
    def validate_dates(cls, v):
        """Validate date format YYYY-MM-DD"""
        date_pattern = re.compile(r'^\d{4}-\d{2}-\d{2}$')
        for date_str in v:
            if not date_pattern.match(date_str):
                raise ValueError(f"Date {date_str} must be in YYYY-MM-DD format")
        return v


class VerificationSchema(BaseModel):
    """Schema for document verification JSON output"""
    verification_status: str = Field(..., pattern=r'^(verified|unverified|partial)$')
    document_type: str = Field(..., min_length=1)
    confidence_level: int = Field(..., ge=0, le=100)
    entities: List[str] = Field(..., min_items=0)
    summary: str = Field(..., min_length=10, max_length=500)
    key_findings: List[str] = Field(..., min_items=1, max_items=10)
    extracted_dates: List[str] = Field(..., min_items=0)
    
    @validator('extracted_dates')
    def validate_dates(cls, v):
        """Validate date format YYYY-MM-DD"""
        date_pattern = re.compile(r'^\d{4}-\d{2}-\d{2}$')
        for date_str in v:
            if not date_pattern.match(date_str):
                raise ValueError(f"Date {date_str} must be in YYYY-MM-DD format")
        return v


class RiskAssessmentSchema(BaseModel):
    """Schema for risk assessment JSON output"""
    overall_risk_score: int = Field(..., ge=0, le=100)
    risk_categories: Dict[str, int] = Field(...)
    risk_factors: List[str] = Field(..., min_items=1)
    mitigation_strategies: List[str] = Field(..., min_items=1)
    summary: str = Field(..., min_length=10, max_length=500)
    key_findings: List[str] = Field(..., min_items=1, max_items=10)
    extracted_dates: List[str] = Field(..., min_items=0)
    
    @validator('risk_categories')
    def validate_risk_categories(cls, v):
        """Validate risk category scores"""
        required_categories = ['market_risk', 'credit_risk', 'operational_risk', 'liquidity_risk']
        for category in required_categories:
            if category not in v:
                raise ValueError(f"Missing required risk category: {category}")
            if not (0 <= v[category] <= 100):
                raise ValueError(f"Risk score for {category} must be between 0 and 100")
        return v
    
    @validator('extracted_dates')
    def validate_dates(cls, v):
        """Validate date format YYYY-MM-DD"""
        date_pattern = re.compile(r'^\d{4}-\d{2}-\d{2}$')
        for date_str in v:
            if not date_pattern.match(date_str):
                raise ValueError(f"Date {date_str} must be in YYYY-MM-DD format")
        return v


def extract_json_from_text(text: str) -> str:
    """Extract JSON from text that might contain additional content"""
    # Try to find JSON object in the text
    json_pattern = r'\{.*\}'
    matches = re.findall(json_pattern, text, re.DOTALL)
    
    if matches:
        # Return the first (and hopefully only) JSON object found
        return matches[0]
    
    # If no JSON found, return the original text
    return text


def validate_financial_analysis_json(json_str: str) -> Dict[str, Any]:
    """
    Validate and parse financial analysis JSON output
    
    Args:
        json_str: JSON string to validate
        
    Returns:
        Validated JSON data as dictionary
        
    Raises:
        ValueError: If JSON is invalid or doesn't match schema
    """
    try:
        # Extract JSON from text if needed
        clean_json = extract_json_from_text(json_str.strip())
        
        # Parse JSON
        data = json.loads(clean_json)
        
        # Validate against schema
        validated_data = FinancialAnalysisSchema(**data)
        
        return validated_data.dict()
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format: {e}")
    except Exception as e:
        raise ValueError(f"JSON validation failed: {e}")


def validate_verification_json(json_str: str) -> Dict[str, Any]:
    """
    Validate and parse verification JSON output
    
    Args:
        json_str: JSON string to validate
        
    Returns:
        Validated JSON data as dictionary
        
    Raises:
        ValueError: If JSON is invalid or doesn't match schema
    """
    try:
        # Extract JSON from text if needed
        clean_json = extract_json_from_text(json_str.strip())
        
        # Parse JSON
        data = json.loads(clean_json)
        
        # Validate against schema
        validated_data = VerificationSchema(**data)
        
        return validated_data.dict()
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format: {e}")
    except Exception as e:
        raise ValueError(f"JSON validation failed: {e}")


def validate_risk_assessment_json(json_str: str) -> Dict[str, Any]:
    """
    Validate and parse risk assessment JSON output
    
    Args:
        json_str: JSON string to validate
        
    Returns:
        Validated JSON data as dictionary
        
    Raises:
        ValueError: If JSON is invalid or doesn't match schema
    """
    try:
        # Extract JSON from text if needed
        clean_json = extract_json_from_text(json_str.strip())
        
        # Parse JSON
        data = json.loads(clean_json)
        
        # Validate against schema
        validated_data = RiskAssessmentSchema(**data)
        
        return validated_data.dict()
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format: {e}")
    except Exception as e:
        raise ValueError(f"JSON validation failed: {e}")


def create_fallback_response(error_message: str, response_type: str = "analysis") -> Dict[str, Any]:
    """
    Create a fallback response when JSON validation fails
    
    Args:
        error_message: Error message to include
        response_type: Type of response (analysis, verification, risk)
        
    Returns:
        Fallback JSON response
    """
    if response_type == "analysis":
        return {
            "summary": f"Analysis failed due to validation error: {error_message}",
            "entities": [],
            "numerical_table": [],
            "key_findings": ["JSON validation failed", "Please check document format"],
            "risk_score": 50,
            "extracted_dates": []
        }
    elif response_type == "verification":
        return {
            "verification_status": "unverified",
            "document_type": "unknown",
            "confidence_level": 0,
            "entities": [],
            "summary": f"Verification failed due to validation error: {error_message}",
            "key_findings": ["Verification failed", "Please check document format"],
            "extracted_dates": []
        }
    elif response_type == "risk":
        return {
            "overall_risk_score": 50,
            "risk_categories": {
                "market_risk": 50,
                "credit_risk": 50,
                "operational_risk": 50,
                "liquidity_risk": 50
            },
            "risk_factors": ["Assessment failed due to validation error"],
            "mitigation_strategies": ["Please check document format and try again"],
            "summary": f"Risk assessment failed due to validation error: {error_message}",
            "key_findings": ["Risk assessment failed", "Please check document format"],
            "extracted_dates": []
        }
