import os
from datetime import date

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="River Station API")

def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "db"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "river_station"),
        user=os.getenv("POSTGRES_USER", "student"),
        password=os.getenv("POSTGRES_PASSWORD", "student123")
    )

class Passenger(BaseModel):
    last_name: str
    first_name: str
    middle_name: str | None = None
    birth_date: date | None = None
    telephone: str | None = None
    email: str | None = None
    sex: str | None = None

@app.get("/")
def home():
    return {"message": "River Station API is running"}

@app.post("/passengers")
def create_passenger(passenger: Passenger):
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO passengers
                    (last_name, first_name, middle_name,
                     birth_date, telephone, email, sex)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        passenger.last_name,
                        passenger.first_name,
                        passenger.middle_name,
                        passenger.birth_date,
                        passenger.telephone,
                        passenger.email,
                        passenger.sex
                    )
                )
                passenger_id = cur.fetchone()[0]

        return {
            "message": "Passenger created",
            "id": passenger_id
        }

    except psycopg.Error as error:
        raise HTTPException(status_code=500, detail=str(error))

@app.get("/passengers")
def get_passengers():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, last_name, first_name, middle_name,
                           birth_date, telephone, email, sex
                    FROM passengers
                    ORDER BY id
                    """
                )

                columns = [column.name for column in cur.description]
                rows = cur.fetchall()

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    except psycopg.Error as error:
        raise HTTPException(status_code=500, detail=str(error))
# Проверка кэширования Docker build