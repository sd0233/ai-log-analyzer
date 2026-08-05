from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.auth import require_auth
from app.database import get_db
from app.schemas import NLQueryRequest, NLQueryResponse
from app.services import nl_query_service

router = APIRouter(prefix="/api/query", tags=["query"], dependencies=[Depends(require_auth)])


@router.post("", response_model=NLQueryResponse)
def natural_language_query(payload: NLQueryRequest, db: Session = Depends(get_db)):
    filters, results, answer = nl_query_service.run_query(db, payload.question)
    return NLQueryResponse(
        question=payload.question,
        interpreted_filters={k: v for k, v in filters.items() if v is not None},
        result_count=len(results),
        results=results,
        answer=answer,
    )
