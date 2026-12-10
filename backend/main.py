from fastapi import FastAPI, HTTPException
from players import get_players, create_player
from schemas import PlayerCreate, PlayerResponse
from database import get_connection
import psycopg
import logging

app = FastAPI(title="Aim Trainer API")
logger = logging.getLogger(__name__)

@app.get("/")
def root():
    return {"message": "Aim Trainer API is running"}

@app.get("/health/database")
def database_health():
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1;")
                result = cursor.fetchone()

        return {
            "database": "connected",
            "result": result[0]
        }

    except (psycopg.Error, KeyError) as exc:
        logger.error(
            "Database connection failed: %s",
            type(exc).__name__
        )

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        ) from exc

@app.get("/players", response_model=list[PlayerResponse])
def list_players():
    try:
        return get_players()

    except (psycopg.OperationalError, KeyError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        ) from exc


@app.post("/players", response_model=PlayerResponse, status_code=201)
def register_player(player: PlayerCreate):
    try:
        return create_player(player.username)

    except psycopg.errors.UniqueViolation as exc:
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        ) from exc

    except (psycopg.errors.CheckViolation,
            psycopg.errors.StringDataRightTruncation) as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid username"
        ) from exc

    except (psycopg.OperationalError, KeyError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        ) from exc