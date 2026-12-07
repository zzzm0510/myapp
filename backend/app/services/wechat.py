import httpx
from fastapi import HTTPException

from app.config import settings

CODE2SESSION_URL = "https://api.weixin.qq.com/sns/jscode2session"


async def code_to_session(code: str) -> dict:
    """用小程序 code 换取 openid / unionid。"""
    if not settings.wx_appid or not settings.wx_secret:
        raise HTTPException(
            status_code=500,
            detail="后端未配置 WX_APPID / WX_SECRET，请在 backend/.env 中填写",
        )

    params = {
        "appid": settings.wx_appid,
        "secret": settings.wx_secret,
        "js_code": code,
        "grant_type": "authorization_code",
    }

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(CODE2SESSION_URL, params=params)

    try:
        data = response.json()
    except ValueError as exc:
        raise HTTPException(status_code=502, detail="微信接口返回异常") from exc

    if data.get("errcode"):
        raise HTTPException(
            status_code=400,
            detail=f"微信登录失败：{data.get('errmsg', 'unknown error')}",
        )

    if not data.get("openid"):
        raise HTTPException(status_code=502, detail="微信接口未返回 openid")

    return data
