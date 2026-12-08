from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.account import router as account_router
from app.api.archives import router as archives_router
from app.api.auth import router as auth_router
from app.api.checkins import router as checkins_router
from app.api.families import router as families_router
from app.api.habits import router as habits_router
from app.api.health import router as health_router
from app.api.home import router as home_router
from app.api.settings import router as settings_router
from app.config import settings
from app.errors import ApiError

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    docs_url=None,
    redoc_url=None,
    openapi_url="/openapi.json" if settings.debug else None,
)

# 仅开发环境暴露接口文档，生产环境不对外提供 /docs 与 openapi schema
if settings.debug:
    STATIC_DIR = Path(__file__).resolve().parent / "static"
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    @app.get("/docs", include_in_schema=False)
    def custom_docs() -> HTMLResponse:
        # 使用本地静态资源，避免 CDN 无法访问导致 SwaggerUIBundle is not defined
        return get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=f"{app.title} - Swagger UI",
            swagger_js_url="/static/swagger-ui/swagger-ui-bundle.js",
            swagger_css_url="/static/swagger-ui/swagger-ui.css",
            swagger_favicon_url="/static/swagger-ui/favicon-32x32.png",
        )

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(families_router, prefix="/api")
app.include_router(habits_router, prefix="/api")
app.include_router(home_router, prefix="/api")
app.include_router(checkins_router, prefix="/api")
app.include_router(archives_router, prefix="/api")
app.include_router(settings_router, prefix="/api")
app.include_router(account_router, prefix="/api")


@app.exception_handler(ApiError)
async def api_error_handler(request: Request, exc: ApiError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message, "data": None},
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": exc.detail, "data": None},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"code": 422, "message": "参数校验失败", "data": None},
    )


@app.get("/")
def root() -> dict:
    return {"code": 0, "message": "ok", "data": {"service": settings.app_name}}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
