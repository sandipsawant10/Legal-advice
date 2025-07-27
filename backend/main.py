from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Input model for /process_query
class QueryInput(BaseModel):
    query: str
    document: str  # For now, accept document as text; PDF support later

# Health endpoint
@app.get("/health")
async def health_check():
    return {"status": "OK"}

# Process query endpoint
@app.post("/process_query")
async def process_query(input_data: QueryInput):
    try:
        query = input_data.query
        document = input_data.document

        # Placeholder logic (to be replaced with parsing, search, evaluation)
        if not query or not document:
            raise HTTPException(status_code=400, detail="Query and document are required")

        # Static response for testing
        response = {
            "query": query,
            "parsed_query": {},  # Will be filled by spaCy parsing
            "decision": "rejected",  # Placeholder
            "amount": 0,  # Placeholder
            "justifications": ["Placeholder: Processing not implemented yet"],
            "references": []  # Will include document sections
        }

        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")