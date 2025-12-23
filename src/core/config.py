import os
from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI-Powered Payroll Query and Management System"
    DATABASE_URL: str = "postgresql://postgres:1234@localhost:5432/payroll_data"
    SECRET_KEY: str ="7c4f2bdf9e1f4c8caa3f9c0f90a1b23d7dc4e6d81f947aa21d4fa2a7c9be32ef"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60*24
    ALGORITHM: str = "HS256"
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY")
    QUAD_DIR: str = os.getenv("CHROMA_DIR", "./vectorstore/vector_db")
    VECTOR_CHUNK_SIZE: int = int(os.getenv("VECTOR_CHUNK_SIZE", "500"))
    VECTOR_CHUNK_OVERLAP: int = int(os.getenv("VECTOR_CHUNK_OVERLAP", "50"))
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6380
    REDIS_DB: int = 0
    REDIS_TTL: int = 3600   # 1 hour


    model_config = ConfigDict(env_file=".env", extra="allow")



settings = Settings()
