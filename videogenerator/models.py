
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class VideoLanguage(str, Enum):
    ENGLISH = "en"
    UZBEK = "uz"


class VisualType(str, Enum):
    IMAGE = "image"
    DIAGRAM = "diagram"
    CHART = "chart"
    MOTION_GRAPHIC = "motion_graphic"
    AI_VIDEO = "ai_video"


class VideoJobStatus(str, Enum):
    QUEUED = "queued"
    RESEARCHING = "researching"
    SCRIPTING = "scripting"
    PLANNING = "planning"
    GENERATING_ASSETS = "generating_assets"
    RENDERING = "rendering"
    QUALITY_CHECK = "quality_check"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    UPLOADING = "uploading"
    UPLOADED = "uploaded"
    FAILED = "failed"


class NewsSource(BaseModel):
    title: str
    url: HttpUrl
    publisher: Optional[str] = None


class StoryBrief(BaseModel):
    article_id: int
    title: str
    topic: str
    summary: str
    key_facts: list[str] = Field(default_factory=list)
    sources: list[NewsSource] = Field(default_factory=list)
    uncertainty_notes: list[str] = Field(default_factory=list)

class VisualDataPoint(BaseModel):
    """A numeric value extracted from a verified source."""

    label: str
    value: float
    source_id: str

class ScriptSegment(BaseModel):
    segment_id: str
    narration: str
    estimated_duration: float = Field(gt=0)
    visual_description: str

    # Optional structured visual information from research/script generation.
    visual_title: Optional[str] = None
    visual_data: list[VisualDataPoint] = Field(default_factory=list)
    visual_components: list[str] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)
    data_sources: list[str] = Field(default_factory=list)






class VisualSpec(BaseModel):
    """Structured instructions for generating one scene visual."""

    visual_type: VisualType
    title: str
    visual_prompt: str

    # Only verified, source-backed numeric values belong here.
    data: list[VisualDataPoint] = Field(default_factory=list)

    # Explicit workflow or architecture components.
    components: list[str] = Field(default_factory=list)

    # IDs of research sources supporting this visual.
    source_ids: list[str] = Field(default_factory=list)

    # Optional source URLs or document references.
    data_sources: list[str] = Field(default_factory=list)


class VideoScript(BaseModel):
    article_id: int
    language: VideoLanguage
    title: str
    description: str
    segments: list[ScriptSegment] = Field(default_factory=list)



class Scene(BaseModel):
    scene_id: str
    start_time: float = Field(ge=0)
    duration: float = Field(gt=0)
    narration: str
    visual_type: VisualType
    visual_spec: Optional[VisualSpec] = None
    visual_prompt: str
    caption: Optional[str] = None
    source_ids: list[str] = Field(default_factory=list)
    transition: str = "cut"


class ScenePlan(BaseModel):
    article_id: int
    language: VideoLanguage
    scenes: list[Scene] = Field(default_factory=list)

    @property
    def total_duration(self) -> float:
        if not self.scenes:
            return 0.0

        return max(
            scene.start_time + scene.duration
            for scene in self.scenes
        )


class VideoAsset(BaseModel):
    asset_id: str
    asset_type: VisualType
    file_path: str
    prompt: Optional[str] = None
    source_url: Optional[HttpUrl] = None
    language: Optional[VideoLanguage] = None


class VideoJob(BaseModel):
    job_id: str
    article_id: int
    status: VideoJobStatus = VideoJobStatus.QUEUED
    languages: list[VideoLanguage] = Field(
        default_factory=lambda: [
            VideoLanguage.ENGLISH,
            VideoLanguage.UZBEK,
        ]
    )
    output_paths: dict[str, str] = Field(default_factory=dict)
    estimated_cost_usd: float = Field(default=0.0, ge=0)
    actual_cost_usd: float = Field(default=0.0, ge=0)
    error_message: Optional[str] = None
