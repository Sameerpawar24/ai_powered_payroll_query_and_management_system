import time
import json
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, Response
from sqlalchemy.orm import Session
from src.core.config import settings
from src.database.session import SessionLocal
from src.models.logs import Log
from src.core.deps import decode_token




async def async_body_iterator(body: bytes):
    """Restore async body iterator"""
    yield body


class LoggingMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # ---------------- USER ID ----------------

        response: Response = await call_next(request)

        user_id = getattr(request.state, "user_id", None)
        response_time_ms = round((time.time() - start_time) * 1000, 2)

        # ---------------- AI RESPONSE ----------------
        ai_response = None
        if request.url.path.startswith("/chat/ask"):
            try:
                body = b""
                async for chunk in response.body_iterator:
                    body += chunk

                # restore iterator
                response.body_iterator = async_body_iterator(body)

                parsed = json.loads(body.decode("utf-8"))
                ai_response = parsed.get("answer")
            except Exception as e:
                print("AI LOG ERROR:", e)

        # ---------------- SAVE LOG ----------------
        db: Session = SessionLocal()
        try:
            log = Log(
                user_id=user_id,
                endpoint=request.url.path,
                response_time_ms=response_time_ms,
                ai_response=ai_response
            )
            db.add(log)
            db.commit()
        finally:
            db.close()

        return response






# import time
# import json
# from starlette.middleware.base import BaseHTTPMiddleware
# from fastapi import Request, Response
# from sqlalchemy.orm import Session
# from src.database.session import SessionLocal
# from src.models.logs import Log


# async def async_body_iterator(body: bytes):
#     yield body


# class LoggingMiddleware(BaseHTTPMiddleware):

#     async def dispatch(self, request: Request, call_next):
#         start_time = time.time()

        
#         user_id = getattr(request.state, "user_id", None)

#         response: Response = await call_next(request)

#         response_time = round((time.time() - start_time) * 1000, 2)

#         ai_response = None
#         if request.url.path.startswith("/ask"):
#             try:
#                 body = b""
#                 async for chunk in response.body_iterator:
#                     body += chunk

#                 response.body_iterator = async_body_iterator(body)

#                 parsed = json.loads(body.decode("utf-8"))
#                 ai_response = parsed.get("answer")
#             except Exception as e:
#                 print("AI LOG ERROR:", e)

#         db: Session = SessionLocal()
#         try:
#             log = Log(
#                 user_id=user_id,
#                 endpoint=request.url.path,
#                 response_time_ms=response_time,
#                 ai_response=ai_response
#             )
#             db.add(log)
#             db.commit()
#         finally:
#             db.close()

#         return response






















# import time
# import json
# from starlette.middleware.base import BaseHTTPMiddleware
# from fastapi import Request, Response
# from sqlalchemy.orm import Session

# from src.database.session import SessionLocal
# from src.models.logs import Log
# from src.core.deps import decode_token


# async def async_body_iterator(body: bytes):
#     """Restore async body iterator"""
#     yield body

# class LoggingMiddleware(BaseHTTPMiddleware):

#     async def dispatch(self, request: Request, call_next):
#         start_time = time.time()

#         response: Response = await call_next(request)

#         response_time = round(time.time() - start_time, 4)

#         # ---------------- USER ID ----------------
#         user_id = None
#         auth = request.headers.get("Authorization")
#         if auth and auth.startswith("Bearer "):
#             try:
#                 token = auth.split(" ")[1]
#                 payload = decode_token(token)
#                 user_id = payload.get("user_id")
#             except Exception:
#                 pass

#         # ---------------- AI RESPONSE ----------------
#         ai_response = None

#         if request.url.path.startswith("/ask"):
#             try:
#                 body = b""
#                 async for chunk in response.body_iterator:
#                     body += chunk

#                 # restore async iterator (CRITICAL FIX)
#                 response.body_iterator = async_body_iterator(body)

#                 parsed = json.loads(body.decode("utf-8"))
#                 ai_response = parsed.get("answer")

#             except Exception:
#                 ai_response = None

#         # ---------------- SAVE LOG ----------------
#         db: Session = SessionLocal()
#         try:
#             log = Log(
#                 user_id=user_id,
#                 endpoint=request.url.path,
#                 response_time_ms=response_time,
#                 ai_response=ai_response
#             )
#             db.add(log)
#             db.commit()
#         finally:
#             db.close()

#         return response
