
from videogenerator.quality_check import check_video


def main() -> None:
    result = check_video(
        video_path="output/test_ai_news.mp4",
        subtitle_path="output/test_ai_news_assets/subtitles.srt",
    )

    print("QC PASSED:", result["passed"])
    print("Duration:", result["duration"])
    print("Checks:", result["checks"])
    print("Warnings:", result["warnings"])
    print("Errors:", result["errors"])


if __name__ == "__main__":
    main()
