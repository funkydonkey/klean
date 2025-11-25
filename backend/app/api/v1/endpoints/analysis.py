"""Analysis endpoints."""
import math
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.analysis import Analysis
from app.models.user import User
from app.schemas.analysis import (
    AnalysisCreate,
    AnalysisDetail,
    AnalysisList,
    AnalysisListItem,
    AnalysisResponse,
    AnalysisResults,
)
from app.services.analysis_service import AnalysisService
from app.services.storage_service import StorageService

router = APIRouter()


@router.post("/analyze", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def create_analysis(
    image: Annotated[UploadFile, File(...)],
    dashboard_type: Annotated[str | None, Form()] = None,
    context: Annotated[str | None, Form()] = None,
    target_audience: Annotated[str | None, Form()] = None,
    current_user: Annotated[User, Depends(get_current_user)] = Depends(),
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(),
) -> AnalysisResponse:
    """Create a new dashboard analysis."""
    # Validate file
    storage_service = StorageService()
    if not storage_service.validate_file(image):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type or size",
        )

    # Create analysis record
    analysis = Analysis(
        user_id=current_user.id,
        image_url="",  # Will be updated after upload
        dashboard_type=dashboard_type,
        context=context,
        target_audience=target_audience,
        status="pending",
    )

    db.add(analysis)
    await db.commit()
    await db.refresh(analysis)

    # Upload image to S3
    try:
        image_url = await storage_service.upload_image(image, str(analysis.id))
        thumbnail_url = await storage_service.create_thumbnail(image, str(analysis.id))

        analysis.image_url = image_url
        analysis.thumbnail_url = thumbnail_url
        await db.commit()

        # Enqueue analysis task
        analysis_service = AnalysisService()
        await analysis_service.enqueue_analysis(str(analysis.id))

        return AnalysisResponse(
            analysis_id=analysis.id,
            status="processing",
            estimated_time_seconds=15,
        )

    except Exception as e:
        analysis.status = "failed"
        analysis.error_message = str(e)
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process image: {str(e)}",
        )


@router.get("/analyze/{analysis_id}", response_model=AnalysisDetail)
async def get_analysis(
    analysis_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Analysis:
    """Get analysis by ID."""
    result = await db.execute(select(Analysis).where(Analysis.id == analysis_id))
    analysis = result.scalar_one_or_none()

    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found",
        )

    if analysis.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )

    return analysis


@router.get("/analyses", response_model=AnalysisList)
async def list_analyses(
    page: int = 1,
    limit: int = 20,
    current_user: Annotated[User, Depends(get_current_user)] = Depends(),
    db: Annotated[AsyncSession, Depends(get_db)] = Depends(),
) -> AnalysisList:
    """List user's analyses with pagination."""
    # Get total count
    count_result = await db.execute(
        select(func.count(Analysis.id)).where(Analysis.user_id == current_user.id)
    )
    total = count_result.scalar_one()

    # Get paginated results
    offset = (page - 1) * limit
    result = await db.execute(
        select(Analysis)
        .where(Analysis.user_id == current_user.id)
        .order_by(Analysis.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    analyses = result.scalars().all()

    items = [
        AnalysisListItem(
            analysis_id=a.id,
            thumbnail_url=a.thumbnail_url,
            overall_score=a.overall_score,
            status=a.status,
            created_at=a.created_at,
        )
        for a in analyses
    ]

    return AnalysisList(
        items=items,
        total=total,
        page=page,
        pages=math.ceil(total / limit) if total > 0 else 0,
    )
