
from __future__ import annotations

import re

from videogenerator.models import (
    Scene,
    ScenePlan,
    VideoScript,
    VisualSpec,
    VisualType,
)


def detect_visual_type(description: str) -> VisualType:
    """Select a visual type using explicit description keywords."""

    text = description.lower()

    if any(word in text for word in [
        "chart", "graph", "statistics", "data visualization",
    ]):
        return VisualType.CHART

    if any(word in text for word in [
        "diagram", "architecture", "process",
        "workflow", "pipeline", "system design",
    ]):
        return VisualType.DIAGRAM

    if any(word in text for word in [
        "animation", "animated", "motion graphic",
    ]):
        return VisualType.MOTION_GRAPHIC

    if any(word in text for word in [
        "video clip", "ai video", "moving scene",
    ]):
        return VisualType.AI_VIDEO

    return VisualType.IMAGE


def extract_explicit_components(description: str) -> list[str]:
    """
    Extract only explicitly written workflow components.

    Example:
        Workflow: Camera -> Perception -> Planning -> Control
    """

    if not description:
        return []

    match = re.search(
        r"(?:workflow|process|components|steps|pipeline)\s*:\s*(.+)",
        description,
        flags=re.IGNORECASE | re.DOTALL,
    )

    text = match.group(1) if match else description

    if not re.search(r"->|→|➜|⟶", text):
        return []

    parts = re.split(r"\s*(?:->|→|➜|⟶)\s*", text)

    components = [
        part.strip(" .,:;|-")[:55]
        for part in parts
        if part.strip(" .,:;|-")
    ]

    return components[:8] if len(components) >= 2 else []


def build_scene_plan(script: VideoScript) -> ScenePlan:
    """Convert script segments into a timed, structured scene plan."""

    scenes: list[Scene] = []
    current_time = 0.0

    for index, segment in enumerate(script.segments, start=1):
        description = segment.visual_description or ""
        visual_type = detect_visual_type(description)

        # Data and sources must come from the upstream research/script stage.
        visual_data = list(segment.visual_data)
        source_ids = list(segment.source_ids)
        data_sources = list(segment.data_sources)

        # Do not create a chart from unsupported or unreferenced values.
        if visual_type == VisualType.CHART:
            visual_data = [
                point
                for point in visual_data
                if point.source_id and point.source_id in source_ids
            ]

        components = list(segment.visual_components)

        if visual_type == VisualType.DIAGRAM and not components:
            components = extract_explicit_components(description)

        visual_spec = VisualSpec(
            visual_type=visual_type,
            title=(
                segment.visual_title
                or script.title
                or "AI News Explainer"
            ),
            visual_prompt=description,
            data=visual_data,
            components=components,
            source_ids=source_ids,
            data_sources=data_sources,
        )

        scene = Scene(
            scene_id=f"scene_{index:03d}",
            start_time=current_time,
            duration=segment.estimated_duration,
            narration=segment.narration,
            visual_type=visual_type,
            visual_prompt=description,
            caption=None,
            source_ids=source_ids,
            transition="cut",
            visual_spec=visual_spec,
        )

        scenes.append(scene)
        current_time += segment.estimated_duration

    return ScenePlan(
        article_id=script.article_id,
        language=script.language,
        scenes=scenes,
    )
