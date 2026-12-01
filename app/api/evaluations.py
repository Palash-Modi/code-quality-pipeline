from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.evaluation import CodeEvaluation
from app.schemas.evaluation import EvaluationCreate, EvaluationResponse

router = APIRouter(prefix="/v1/evaluations", tags=["evaluations"])


@router.post("", response_model=EvaluationResponse, status_code=status.HTTP_201_CREATED)
def create_evaluation(
    payload: EvaluationCreate,
    db: Session = Depends(get_db),
) -> CodeEvaluation:
    evaluation = CodeEvaluation(**payload.model_dump())
    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)
    return evaluation


@router.get("", response_model=list[EvaluationResponse], status_code=status.HTTP_200_OK)
def list_evaluations(
    repository: str | None = Query(default=None, min_length=1, max_length=200),
    status_filter: str | None = Query(
    default=None,
    alias="status",
    pattern="^(passed|failed|warning)$",
),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[CodeEvaluation]:
    stmt = select(CodeEvaluation)

    if repository is not None:
        stmt = stmt.where(CodeEvaluation.repository == repository)
    if status_filter is not None:
        stmt = stmt.where(CodeEvaluation.status == status_filter)

    stmt = stmt.order_by(CodeEvaluation.id.desc()).offset(offset).limit(limit)
    rows = db.execute(stmt).scalars().all()
    return list(rows)


@router.get("/{evaluation_id}", response_model=EvaluationResponse, status_code=status.HTTP_200_OK)
def get_evaluation(
    evaluation_id: int,
    db: Session = Depends(get_db),
) -> CodeEvaluation:
    evaluation = db.get(CodeEvaluation, evaluation_id)
    if evaluation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Evaluation with id {evaluation_id} not found",
        )
    return evaluation