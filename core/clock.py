from datetime import datetime, time, timezone

def ny_now() -> datetime:
    # naive UTC->use system tz; keep simple for demo
    return datetime.now(timezone.utc)

def in_rth(n: datetime, open_t: time, close_t: time) -> bool:
    tt = n.timetz()
    return (tt >= open_t) and (tt <= close_t)