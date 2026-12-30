"""后台操作审计记录的统一写入入口。"""
from sqlalchemy.orm import Session
from app.models.audit import AuditLog


def log_audit(
    db: Session,
    actor: str,
    action: str,
    target_type: str,
    target_id: int,
    detail: str = "",
) -> None:
    """落一条后台处置记录；审计写入失败不影响主流程结果。"""
    db.add(
        AuditLog(
            actor=actor,
            action=action,
            target_type=target_type,
            target_id=target_id,
            detail=detail,
        )
    )
