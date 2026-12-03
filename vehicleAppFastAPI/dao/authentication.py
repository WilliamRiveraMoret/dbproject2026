from config.dbconfig import PG_DB_CONFIG, POOL_CONFIG, SCHEMA
from psycopg2.pool import SimpleConnectionPool
from psycopg2.extras import DictCursor
from pydantic import BaseModel
import hashlib
import os

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class AuthDAO:
    def __init__(self):
        self.pool = SimpleConnectionPool(
            POOL_CONFIG["minconn"],
            POOL_CONFIG["maxconn"],
            **PG_DB_CONFIG,
        )

    def _hash_password(self, password: str, salt: str = None) -> str:
        """
        Returns a salted hash in the format: salt$hash
        If no salt is provided, generates a new one.
        """
        if salt is None:
            salt = os.urandom(16).hex()
        
        hash_bytes = hashlib.sha256((salt + password).encode('utf-8')).hexdigest()
        return f"{salt}${hash_bytes}"

    def _verify_password(self, password: str, stored_hash: str) -> bool:
        """Splits the stored hash to recover the salt, then re-hashes the password."""
        try:
            salt, _ = stored_hash.split("$", 1)
        except ValueError:
            return False
        return self._hash_password(password, salt) == stored_hash

    def create_user(self, payload: UserCreate) -> bool:
        conn = self.pool.getconn()
        try:
            cursor = conn.cursor(cursor_factory=DictCursor)

            cursor.execute(
                f"SELECT 1 FROM {SCHEMA}.login WHERE username = %s",
                (payload.username,),
            )
            if cursor.fetchone() is not None:
                cursor.close()
                raise ValueError("username")
            
            hashed_pw = self._hash_password(payload.password)

            cursor.execute(
                f"""
                INSERT INTO {SCHEMA}.login (username, password_hash)
                VALUES (%s, %s)
                """,
                (payload.username, hashed_pw),
            )
            conn.commit()
            cursor.close()
            return True
        except Exception:
            conn.rollback()
            raise
        finally:
            self.pool.putconn(conn)

    def verify_user(self, payload: UserLogin) -> bool:
        conn = self.pool.getconn()
        try:
            cursor = conn.cursor(cursor_factory=DictCursor)
            cursor.execute(
                f"SELECT password_hash FROM {SCHEMA}.login WHERE username = %s",
                (payload.username,),
            )
            row = cursor.fetchone()
            cursor.close()

            if row is None:
                return False
            return self._verify_password(payload.password, row['password_hash'])
        finally:
            self.pool.putconn(conn)