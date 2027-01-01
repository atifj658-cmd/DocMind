
import sqlite3
import shutil
import uuid
import re

from pathlib import Path
from datetime import datetime, timezone, timedelta

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from pydantic import BaseModel, Field
from pwdlib import PasswordHash

from database import init_db, get_db_connection
from pdf_processor import extract_pdf_text
from docx_processor import extract_docx_text
from excel_processor import extract_excel_text
import os
import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
# Environment variables load karna
load_dotenv()

# JWT secret key
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not JWT_SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is missing from .env")

JWT_ALGORITHM = "HS256"

# Token 60 minutes tak valid rahega
ACCESS_TOKEN_EXPIRE_MINUTES = 60
app = FastAPI(
    title="DocMind API",
    description="AI Smart Document Workspace Backend",
    version="1.0.0"
)
# Password hashing setup
password_hash = PasswordHash.recommended()
# Bearer token authentication
security = HTTPBearer()

# Register request ka data validate karna
class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=128)
    # Login request data
class LoginRequest(BaseModel):
    email: str
    password: str
# Initialize the database
init_db()
# React frontend ko backend access ki permission
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Documents upload karne ke liye folder
UPLOAD_DIR = Path("uploads")

# Agar uploads folder nahi hai to automatically bana do
UPLOAD_DIR.mkdir(exist_ok=True)

# Allowed document extensions
ALLOWED_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx"
}
@app.get("/")
def home():
    return {
        "message": "Welcome to DocMind Backend!",
        "status": "Running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):

    # Original filename safely extract karo
    original_name = Path(file.filename or "").name

    # File extension check karo
    file_extension = Path(original_name).suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type"
        )

    # File content read karo
    file_content = await file.read(20 * 1024 * 1024 + 1)

    # Empty file reject karo
    if len(file_content) == 0:
        raise HTTPException(
            status_code=400,
            detail="Empty file is not allowed"
        )

    # Maximum size 20 MB
    if len(file_content) > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 20 MB"
        )

    # Unique document ID
    file_id = str(uuid.uuid4())

    # Unique stored filename
    saved_filename = f"{file_id}{file_extension}"

    # File storage location
    file_path = UPLOAD_DIR / saved_filename

    # Actual file save karo
    file_path.write_bytes(file_content)

    # Upload date and time
    uploaded_at = datetime.now(timezone.utc).isoformat()

    # Database connection
    connection = get_db_connection()

    try:
        # Document metadata database mein save karo
        connection.execute(
            """
            INSERT INTO documents (
                id,
                original_name,
                stored_name,
                size,
                extension,
                uploaded_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                file_id,
                original_name,
                saved_filename,
                len(file_content),
                file_extension,
                uploaded_at
            )
        )

        # Database changes save karo
        connection.commit()

    except Exception as error:

        # Agar database save fail ho to connection close karo
        connection.close()

        # Saved file ko bhi remove karo taake orphan file na rahe
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Document metadata could not be saved"
        ) from error

    else:
        connection.close()

    # Successful response
    return {
        "id": file_id,
        "name": original_name,
        "stored_name": saved_filename,
        "size": len(file_content),
        "extension": file_extension,
        "uploaded_at": uploaded_at,
        "message": "Document uploaded successfully"
    }

@app.get("/api/documents")
def get_documents():

    connection = get_db_connection()

    try:
        rows = connection.execute(
            """
            SELECT id, original_name, stored_name, size, extension, uploaded_at
            FROM documents
            ORDER BY uploaded_at DESC
            """
        ).fetchall()

        documents = []

        for row in rows:
            documents.append({
                "id": row["id"],
                "name": row["original_name"],
                "stored_name": row["stored_name"],
                "size": row["size"],
                "extension": row["extension"],
                "uploaded_at": row["uploaded_at"]
            })

        return {
            "total": len(documents),
            "documents": documents
        }

    finally:
        connection.close()


@app.delete("/api/documents/{document_id}")
def delete_document(document_id: str):

    connection = get_db_connection()

    try:
        document = connection.execute(
            "SELECT stored_name FROM documents WHERE id = ?",
            (document_id,)
        ).fetchone()

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        file_path = UPLOAD_DIR / document["stored_name"]

        file_path.unlink(missing_ok=True)

        connection.execute(
            "DELETE FROM documents WHERE id = ?",
            (document_id,)
        )

        connection.commit()

        return {
            "message": "Document deleted successfully",
            "id": document_id
        }

    finally:
        connection.close()

@app.get("/api/documents/{document_id}/download")
def download_document(document_id: str):

    connection = get_db_connection()

    try:
        document = connection.execute(
            "SELECT original_name, stored_name FROM documents WHERE id = ?",
            (document_id,)
        ).fetchone()

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        file_path = UPLOAD_DIR / document["stored_name"]

        if not file_path.is_file():
            raise HTTPException(
                status_code=404,
                detail="Document file not found on server"
            )

        return FileResponse(
            path=file_path,
            filename=document["original_name"],
            media_type="application/octet-stream"
        )

    finally:
        connection.close()



@app.get("/api/documents/{document_id}/extract")
def extract_document_text(document_id: str):

    connection = get_db_connection()

    try:
        document = connection.execute(
            """
            SELECT original_name, stored_name, extension
            FROM documents
            WHERE id = ?
            """,
            (document_id,)
        ).fetchone()

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found"
            )

        file_path = UPLOAD_DIR / document["stored_name"]

        if not file_path.is_file():
            raise HTTPException(
                status_code=404,
                detail="Document file not found on server"
            )

        extension = document["extension"]

        # PDF extraction
        if extension == ".pdf":
            extracted_text = extract_pdf_text(file_path)

        # DOCX extraction
        elif extension == ".docx":
            extracted_text = extract_docx_text(file_path)

        # Excel XLSX extraction
        elif extension == ".xlsx":
            extracted_text = extract_excel_text(file_path)

        # Excel XLS extraction
        elif extension == ".xls":
            extracted_text = extract_excel_text(file_path)

        else:
            raise HTTPException(
                status_code=400,
                detail="This file format is not supported for text extraction"
            )

        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found in document"
            )

        # Extracted text database mein save karna
        connection.execute(
            """
            UPDATE documents
            SET extracted_text = ?
            WHERE id = ?
            """,
            (extracted_text, document_id)
        )

        connection.commit()

        return {
            "id": document_id,
            "name": document["original_name"],
            "text": extracted_text,
            "characters": len(extracted_text)
        }

    finally:
        connection.close()
        # User Registration API
@app.post("/api/auth/register")
def register_user(user: RegisterRequest):

    # Email ko lowercase aur spaces se clean karna
    email = user.email.strip().lower()

    # Basic email format validation
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(
            status_code=400,
            detail="Invalid email address"
        )

    # Password ko securely hash karna
    hashed_password = password_hash.hash(user.password)

    # User ki unique ID aur account creation time
    user_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    connection = get_db_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (id, name, email, password_hash, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                user.name.strip(),
                email,
                hashed_password,
                created_at
            )
        )

        connection.commit()

        return {
            "message": "User registered successfully",
            "user_id": user_id,
            "name": user.name.strip(),
            "email": email
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )


    finally:
        connection.close()
# User Login API
@app.post("/api/auth/login")
def login_user(user: LoginRequest):

    # Email clean karna
    email = user.email.strip().lower()

    connection = get_db_connection()

    try:
        # Database se user find karna
        existing_user = connection.execute(
            """
            SELECT id, name, email, password_hash
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        # User exist nahi karta
        if existing_user is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        # Password hash verify karna
        if not password_hash.verify(
            user.password,
            existing_user["password_hash"]
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        # Token expiration time
        expires_at = datetime.now(timezone.utc) + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

        # JWT token generate karna
        token = jwt.encode(
            {
                "sub": existing_user["id"],
                "exp": expires_at,
                "iat": datetime.now(timezone.utc)
            },
            JWT_SECRET_KEY,
            algorithm=JWT_ALGORITHM
        )

        return {
            "message": "Login successful",
            "access_token": token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": {
                "id": existing_user["id"],
                "name": existing_user["name"],
                "email": existing_user["email"]
            }
        }

    finally:
        connection.close()
        # Current logged-in user verify karna
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        # JWT token decode aur verify karna
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        # Token se user ID nikalna
        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"}
            )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    connection = get_db_connection()

    try:
        # Database mein user exist karta hai ya nahi
        current_user = connection.execute(
            """
            SELECT id, name, email
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        if current_user is None:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        return current_user

    finally:
        connection.close()
        # Current user test API
@app.get("/api/auth/me")
def get_my_profile(
    current_user = Depends(get_current_user)
):
    return {
        "message": "Authenticated successfully",
        "user": {
            "id": current_user["id"],
            "name": current_user["name"],
            "email": current_user["email"]
        }
    }