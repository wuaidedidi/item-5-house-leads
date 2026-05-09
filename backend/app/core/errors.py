from dataclasses import dataclass

from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError


@dataclass
class BusinessError(Exception):
    message: str
    code: int = 400


def success_response(data=None, message: str = "操作成功"):
    return {"code": 200, "message": message, "data": data}


def error_response(message: str, code: int = 400, http_status: int = 200):
    return JSONResponse(status_code=http_status, content={"code": code, "message": message, "data": None})


def register_exception_handlers(app):
    @app.exception_handler(BusinessError)
    async def business_error_handler(_: Request, exc: BusinessError):
        return error_response(exc.message, exc.code, 200)

    @app.exception_handler(HTTPException)
    async def http_error_handler(_: Request, exc: HTTPException):
        message = str(exc.detail) if exc.detail else "请求失败"
        return error_response(message, exc.status_code, exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_: Request, exc: RequestValidationError):
        message = "参数校验失败"
        if exc.errors():
            first = exc.errors()[0]
            loc = first.get("loc", [])
            field = loc[-1] if loc else "字段"
            raw = first.get("msg", "")
            if "field required" in raw or "missing" in raw:
                message = f"{field}不能为空"
            else:
                message = raw if isinstance(raw, str) and raw else "参数校验失败"
        return error_response(message, 422, 422)

    @app.exception_handler(SQLAlchemyError)
    async def db_error_handler(_: Request, exc: SQLAlchemyError):
        return error_response("系统内部错误，请稍后重试", 500, 500)

    @app.exception_handler(Exception)
    async def generic_error_handler(_: Request, exc: Exception):
        return error_response("系统内部错误，请稍后重试", 500, 500)
