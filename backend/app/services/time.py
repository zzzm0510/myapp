from datetime import date, datetime, timedelta, timezone

CN_TZ = timezone(timedelta(hours=8))


def now_cn() -> datetime:
    """返回中国时区的本地时间（naive，便于写入 MySQL DateTime）。"""
    return datetime.now(CN_TZ).replace(tzinfo=None)


def today_cn() -> date:
    return now_cn().date()


def with_cn_tz(value: datetime) -> datetime:
    return value.replace(tzinfo=CN_TZ)
