"""Analysis service for orchestrating dashboard analysis."""
import time
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.models.analysis import Analysis
from app.services.storage_service import StorageService
from app.services.vlm_service import VLMService


class AnalysisService:
    """Service for orchestrating dashboard analysis."""

    def __init__(self) -> None:
        """Initialize analysis service."""
        self.vlm_service = VLMService()
        self.storage_service = StorageService()

    async def enqueue_analysis(self, analysis_id: str) -> None:
        """Enqueue analysis task (will be replaced with Celery later)."""
        # For MVP, we'll process synchronously
        # In production, this would enqueue a Celery task
        await self.process_analysis(analysis_id)

    async def process_analysis(self, analysis_id: str) -> None:
        """Process analysis (main analysis workflow)."""
        start_time = time.time()

        async with AsyncSessionLocal() as db:
            try:
                # Get analysis record
                analysis_uuid = UUID(analysis_id)
                result = await db.execute(select(Analysis).where(Analysis.id == analysis_uuid))
                analysis = result.scalar_one_or_none()

                if not analysis:
                    raise Exception(f"Analysis {analysis_id} not found")

                # Update status
                analysis.status = "processing"
                await db.commit()

                # Download image from S3
                image_data = await self.storage_service.download_image(analysis.image_url)

                # Analyze with VLM
                vlm_result = await self.vlm_service.analyze_dashboard(
                    image_data=image_data,
                    dashboard_type=analysis.dashboard_type,
                    target_audience=analysis.target_audience,
                    context=analysis.context,
                )

                # Calculate overall score
                overall_score = self.vlm_service.calculate_overall_score(vlm_result)

                # Extract category scores
                category_scores = {
                    "visual_hierarchy": vlm_result["visual_hierarchy"]["score"],
                    "readability": vlm_result["readability"]["score"],
                    "chart_selection": vlm_result["chart_selection"]["score"],
                    "data_context": vlm_result["data_context"]["score"],
                    "color_scheme": vlm_result["color_scheme"]["score"],
                    "cognitive_load": vlm_result["cognitive_load"]["score"],
                }

                # Update analysis record
                processing_time_ms = int((time.time() - start_time) * 1000)

                analysis.status = "completed"
                analysis.overall_score = overall_score
                analysis.category_scores = category_scores
                analysis.recommendations = vlm_result.get("recommendations", [])
                analysis.processing_time_ms = processing_time_ms
                analysis.model_version = self.vlm_service.model

                await db.commit()

            except Exception as e:
                # Handle errors
                if analysis:
                    analysis.status = "failed"
                    analysis.error_message = str(e)
                    await db.commit()

                raise
