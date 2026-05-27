from fastapi import APIRouter, HTTPException, Response

from app.services.response_formatter import get_formatted_report

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{report_id}")
def download_report(report_id: str, format: str = "markdown") -> Response:
    try:
        content, media_type, filename = get_formatted_report(report_id, format)
        return Response(content=content, media_type=media_type, headers={"Content-Disposition": f'attachment; filename="{filename}"'})
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Report not found") from exc
