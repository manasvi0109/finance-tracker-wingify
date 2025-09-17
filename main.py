from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import os
import uuid
import json
import logging
import traceback
from typing import Dict, Any

from crewai import Crew, Process
from agents import financial_analyst, verifier, risk_assessor
from task import analyze_financial_document, verification, risk_assessment
from json_validator import (
    validate_financial_analysis_json,
    validate_verification_json,
    validate_risk_assessment_json,
    create_fallback_response
)

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Financial Document Analyzer")

# Global exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle request validation errors (400)"""
    error_details = []
    for error in exc.errors():
        error_details.append({
            "field": " -> ".join(str(x) for x in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })

    logger.warning(f"Validation error for {request.url}: {error_details}")

    return JSONResponse(
        status_code=400,
        content={
            "status": "error",
            "error_type": "validation_error",
            "message": "Invalid request parameters",
            "details": error_details,
            "timestamp": str(uuid.uuid4())
        }
    )

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle HTTP exceptions"""
    logger.warning(f"HTTP exception for {request.url}: {exc.status_code} - {exc.detail}")

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "error_type": "http_error",
            "message": exc.detail,
            "status_code": exc.status_code,
            "timestamp": str(uuid.uuid4())
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected errors (500)"""
    error_id = str(uuid.uuid4())
    error_traceback = traceback.format_exc()

    logger.error(f"Unexpected error {error_id} for {request.url}: {str(exc)}")
    logger.error(f"Traceback for error {error_id}:\n{error_traceback}")

    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "error_type": "internal_server_error",
            "message": "An unexpected error occurred while processing your request",
            "error_id": error_id,
            "timestamp": str(uuid.uuid4())
        }
    )

# Helper functions for error handling
def validate_file_upload(file: UploadFile) -> None:
    """Validate uploaded file"""
    if not file:
        raise HTTPException(status_code=400, detail="No file provided")

    if not file.filename:
        raise HTTPException(status_code=400, detail="File has no filename")

    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: {file.filename}. Only PDF files are supported"
        )

    # Check file size (limit to 10MB)
    if hasattr(file, 'size') and file.size and file.size > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File too large. Maximum size is 10MB"
        )

def validate_query_parameter(query: str) -> str:
    """Validate and sanitize query parameter"""
    if not query or not query.strip():
        return "Analyze this financial document for investment insights"

    # Sanitize query (remove excessive whitespace, limit length)
    sanitized_query = " ".join(query.strip().split())

    if len(sanitized_query) > 500:
        raise HTTPException(
            status_code=400,
            detail="Query too long. Maximum length is 500 characters"
        )

    return sanitized_query

def validate_analysis_type(analysis_type: str) -> str:
    """Validate analysis type parameter"""
    valid_types = ["analysis", "verification", "risk"]

    if analysis_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid analysis type: {analysis_type}. Must be one of: {', '.join(valid_types)}"
        )

    return analysis_type

def create_success_response(data: Dict[str, Any], message: str = "Success") -> Dict[str, Any]:
    """Create standardized success response"""
    return {
        "status": "success",
        "message": message,
        "data": data,
        "timestamp": str(uuid.uuid4())
    }

def run_crew(query: str, analysis_type: str = "analysis", file_path: str = "data/sample.pdf"):
    """
    Run the crew with comprehensive error handling and JSON validation

    Args:
        query: User query
        analysis_type: Type of analysis (analysis, verification, risk)
        file_path: Path to the financial document

    Returns:
        Validated JSON response

    Raises:
        HTTPException: For validation or processing errors
    """
    operation_id = str(uuid.uuid4())
    logger.info(f"Starting crew operation {operation_id}: {analysis_type} analysis")

    try:
        # Validate inputs
        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=400,
                detail=f"Document file not found: {file_path}"
            )

        # Select appropriate agent and task based on analysis type
        if analysis_type == "verification":
            agents = [verifier]
            tasks = [verification]
        elif analysis_type == "risk":
            agents = [risk_assessor]
            tasks = [risk_assessment]
        else:  # default to analysis
            agents = [financial_analyst]
            tasks = [analyze_financial_document]

        # Create and run crew
        try:
            financial_crew = Crew(
                agents=agents,
                tasks=tasks,
                process=Process.sequential,
            )

            logger.info(f"Operation {operation_id}: Running {analysis_type} analysis for query: {query[:100]}...")
            result = financial_crew.kickoff({'query': query})

        except Exception as crew_error:
            logger.error(f"Operation {operation_id}: Crew execution failed: {str(crew_error)}")
            logger.error(f"Operation {operation_id}: Crew traceback:\n{traceback.format_exc()}")
            raise HTTPException(
                status_code=500,
                detail=f"Analysis engine failed: {str(crew_error)}"
            )

        # Extract and validate the raw output
        try:
            raw_output = str(result)
            logger.info(f"Operation {operation_id}: Raw crew output length: {len(raw_output)} chars")
            logger.debug(f"Operation {operation_id}: Raw output preview: {raw_output[:200]}...")

            # Validate JSON based on analysis type
            if analysis_type == "verification":
                validated_result = validate_verification_json(raw_output)
            elif analysis_type == "risk":
                validated_result = validate_risk_assessment_json(raw_output)
            else:
                validated_result = validate_financial_analysis_json(raw_output)

            logger.info(f"Operation {operation_id}: JSON validation successful")
            return validated_result

        except ValueError as validation_error:
            logger.error(f"Operation {operation_id}: JSON validation failed: {str(validation_error)}")
            logger.error(f"Operation {operation_id}: Raw output that failed validation: {raw_output}")

            # Return fallback response for validation errors
            fallback_response = create_fallback_response(str(validation_error), analysis_type)
            logger.warning(f"Operation {operation_id}: Using fallback response")
            return fallback_response

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Operation {operation_id}: Unexpected error in run_crew: {str(e)}")
        logger.error(f"Operation {operation_id}: Traceback:\n{traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal processing error: {str(e)}"
        )

@app.get("/")
async def root() -> JSONResponse:
    """Basic health check endpoint"""
    try:
        return JSONResponse(
            status_code=200,
            content={
                "status": "healthy",
                "message": "Financial Document Analyzer API is running",
                "timestamp": str(uuid.uuid4())
            }
        )
    except Exception as e:
        logger.error(f"Root endpoint error: {str(e)}")
        raise HTTPException(status_code=500, detail="Health check failed")

@app.post("/analyze")
async def analyze_financial_document_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
    analysis_type: str = Form(default="analysis")
) -> JSONResponse:
    """
    Analyze financial document and provide structured JSON response

    Args:
        file: PDF file to analyze (PDF format, max 10MB)
        query: Analysis query (max 500 characters)
        analysis_type: Type of analysis (analysis, verification, risk)

    Returns:
        JSONResponse: Structured JSON response with validated fields

    Raises:
        400: Invalid file type, missing file, or invalid parameters
        500: Internal processing errors
    """

    request_id = str(uuid.uuid4())
    file_path = None

    logger.info(f"Request {request_id}: Starting document analysis - type: {analysis_type}")

    try:
        # Validate inputs
        validate_file_upload(file)
        sanitized_query = validate_query_parameter(query)
        validated_analysis_type = validate_analysis_type(analysis_type)

        # Generate unique file path
        file_id = str(uuid.uuid4())
        file_path = f"data/financial_document_{file_id}.pdf"

        # Ensure data directory exists
        try:
            os.makedirs("data", exist_ok=True)
        except Exception as dir_error:
            logger.error(f"Request {request_id}: Failed to create data directory: {str(dir_error)}")
            raise HTTPException(
                status_code=500,
                detail="Failed to prepare file storage"
            )

        # Save uploaded file with error handling
        try:
            content = await file.read()

            if not content:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty"
                )

            with open(file_path, "wb") as f:
                f.write(content)

            logger.info(f"Request {request_id}: File saved successfully - size: {len(content)} bytes")

        except Exception as file_error:
            logger.error(f"Request {request_id}: File save failed: {str(file_error)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to save uploaded file: {str(file_error)}"
            )

        # Process the financial document
        try:
            analysis_result = run_crew(
                query=sanitized_query,
                analysis_type=validated_analysis_type,
                file_path=file_path
            )

            logger.info(f"Request {request_id}: Analysis completed successfully")

            response_data = {
                "query": sanitized_query,
                "analysis_type": validated_analysis_type,
                "result": analysis_result,
                "file_processed": file.filename,
                "file_size_bytes": len(content),
                "request_id": request_id
            }

            return JSONResponse(
                status_code=200,
                content=create_success_response(
                    response_data,
                    "Document analysis completed successfully"
                )
            )

        except HTTPException:
            # Re-raise HTTP exceptions from run_crew
            raise
        except Exception as processing_error:
            logger.error(f"Request {request_id}: Processing failed: {str(processing_error)}")
            logger.error(f"Request {request_id}: Processing traceback:\n{traceback.format_exc()}")
            raise HTTPException(
                status_code=500,
                detail=f"Document processing failed: {str(processing_error)}"
            )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Request {request_id}: Unexpected error: {str(e)}")
        logger.error(f"Request {request_id}: Traceback:\n{traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error during document analysis: {str(e)}"
        )

    finally:
        # Clean up uploaded file
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
                logger.debug(f"Request {request_id}: Cleaned up temporary file: {file_path}")
            except Exception as cleanup_error:
                logger.warning(f"Request {request_id}: Failed to cleanup file {file_path}: {str(cleanup_error)}")


@app.post("/verify")
async def verify_document_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default="Verify this financial document")
) -> JSONResponse:
    """
    Verify financial document authenticity and extract metadata

    Args:
        file: PDF file to verify (PDF format, max 10MB)
        query: Verification query (max 500 characters)

    Returns:
        JSONResponse: Structured JSON response with verification status and metadata

    Raises:
        400: Invalid file type, missing file, or invalid parameters
        500: Internal processing errors
    """
    try:
        return await analyze_financial_document_endpoint(file, query, "verification")
    except Exception as e:
        logger.error(f"Verification endpoint error: {str(e)}")
        raise


@app.post("/risk-assessment")
async def risk_assessment_endpoint(
    file: UploadFile = File(...),
    query: str = Form(default="Assess the financial risks in this document")
) -> JSONResponse:
    """
    Perform comprehensive risk assessment of financial document

    Args:
        file: PDF file to assess (PDF format, max 10MB)
        query: Risk assessment query (max 500 characters)

    Returns:
        JSONResponse: Structured JSON response with risk scores and mitigation strategies

    Raises:
        400: Invalid file type, missing file, or invalid parameters
        500: Internal processing errors
    """
    try:
        return await analyze_financial_document_endpoint(file, query, "risk")
    except Exception as e:
        logger.error(f"Risk assessment endpoint error: {str(e)}")
        raise


@app.get("/health")
async def health_check() -> JSONResponse:
    """Detailed health check endpoint with system status"""
    try:
        # Check system components
        health_status = {
            "status": "healthy",
            "service": "Financial Document Analyzer",
            "version": "1.0.0",
            "timestamp": str(uuid.uuid4()),
            "features": {
                "json_validation": True,
                "structured_output": True,
                "risk_assessment": True,
                "document_verification": True,
                "error_handling": True,
                "logging": True
            },
            "system_checks": {}
        }

        # Check data directory
        try:
            os.makedirs("data", exist_ok=True)
            health_status["system_checks"]["data_directory"] = "accessible"
        except Exception:
            health_status["system_checks"]["data_directory"] = "error"
            health_status["status"] = "degraded"

        # Check LLM availability
        try:
            from agents import llm
            health_status["system_checks"]["llm"] = "available" if llm else "fallback_mode"
        except Exception:
            health_status["system_checks"]["llm"] = "error"
            health_status["status"] = "degraded"

        # Check JSON validator
        try:
            from json_validator import validate_financial_analysis_json
            health_status["system_checks"]["json_validator"] = "available"
        except Exception:
            health_status["system_checks"]["json_validator"] = "error"
            health_status["status"] = "degraded"

        status_code = 200 if health_status["status"] == "healthy" else 503

        return JSONResponse(
            status_code=status_code,
            content=health_status
        )

    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        logger.error(f"Health check traceback:\n{traceback.format_exc()}")

        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "message": "Health check failed",
                "error": str(e),
                "timestamp": str(uuid.uuid4())
            }
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)