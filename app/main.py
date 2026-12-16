import os
from datetime import date

import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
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


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Речной вокзал — пассажиры</title>

        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f2f4f7;
                margin: 0;
                padding: 30px;
                color: #222;
            }

            .container {
                max-width: 850px;
                margin: 0 auto;
            }

            h1 {
                text-align: center;
            }

            .card {
                background: white;
                padding: 25px;
                border-radius: 10px;
                margin-bottom: 20px;
                box-shadow: 0 2px 8px #00000012;
            }

            .form-grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 15px;
            }

            label {
                display: block;
                font-size: 14px;
                margin-bottom: 5px;
            }

            input, select {
                width: 100%;
                box-sizing: border-box;
                padding: 10px;
                border: 1px solid #ccc;
                border-radius: 5px;
            }

            button {
                margin-top: 20px;
                padding: 12px 20px;
                border: none;
                border-radius: 5px;
                background: #2463a6;
                color: white;
                cursor: pointer;
                font-size: 15px;
            }

            button:hover {
                background: #174a82;
            }

            #message {
                margin-top: 15px;
                font-weight: bold;
            }

            table {
                width: 100%;
                border-collapse: collapse;
            }

            th, td {
                padding: 10px;
                border-bottom: 1px solid #ddd;
                text-align: left;
            }

            th {
                background: #f2f4f7;
            }

            .table-wrapper {
                overflow-x: auto;
            }

            @media (max-width: 600px) {
                body {
                    padding: 12px;
                }

                .form-grid {
                    grid-template-columns: 1fr;
                }
            }
        </style>
    </head>

    <body>
        <div class="container">
            <h1>Речной вокзал</h1>

            <div class="card">
                <h2>Добавить пассажира</h2>

                <form id="passengerForm">
                    <div class="form-grid">
                        <div>
                            <label for="last_name">Фамилия *</label>
                            <input id="last_name" required>
                        </div>

                        <div>
                            <label for="first_name">Имя *</label>
                            <input id="first_name" required>
                        </div>

                        <div>
                            <label for="middle_name">Отчество</label>
                            <input id="middle_name">
                        </div>

                        <div>
                            <label for="birth_date">Дата рождения</label>
                            <input id="birth_date" type="date">
                        </div>

                        <div>
                            <label for="telephone">Телефон</label>
                            <input id="telephone" type="tel">
                        </div>

                        <div>
                            <label for="email">Электронная почта</label>
                            <input id="email" type="email">
                        </div>

                        <div>
                            <label for="sex">Пол</label>
                            <select id="sex">
                                <option value="">Не указан</option>
                                <option value="male">Мужской</option>
                                <option value="female">Женский</option>
                            </select>
                        </div>
                    </div>

                    <button type="submit">Добавить пассажира</button>
                </form>

                <div id="message"></div>
            </div>

            <div class="card">
                <h2>Список пассажиров</h2>

                <button onclick="loadPassengers()">Обновить список</button>

                <div class="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Фамилия</th>
                                <th>Имя</th>
                                <th>Отчество</th>
                                <th>Дата рождения</th>
                                <th>Телефон</th>
                                <th>Email</th>
                                <th>Пол</th>
                            </tr>
                        </thead>

                        <tbody id="passengersTable"></tbody>
                    </table>
                </div>
            </div>
        </div>

        <script>
            const form = document.getElementById("passengerForm");
            const message = document.getElementById("message");
            const table = document.getElementById("passengersTable");

            form.addEventListener("submit", async function(event) {
                event.preventDefault();

                const passenger = {
                    last_name: document.getElementById("last_name").value,
                    first_name: document.getElementById("first_name").value,
                    middle_name: document.getElementById("middle_name").value || null,
                    birth_date: document.getElementById("birth_date").value || null,
                    telephone: document.getElementById("telephone").value || null,
                    email: document.getElementById("email").value || null,
                    sex: document.getElementById("sex").value || null
                };

                try {
                    const response = await fetch("/passengers", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify(passenger)
                    });

                    const result = await response.json();

                    if (!response.ok) {
                        throw new Error(result.detail || "Не удалось добавить пассажира");
                    }

                    message.textContent = "Пассажир добавлен. ID: " + result.id;
                    message.style.color = "green";

                    form.reset();
                    await loadPassengers();

                } catch (error) {
                    message.textContent = "Ошибка: " + error.message;
                    message.style.color = "red";
                }
            });


            async function loadPassengers() {
                try {
                    const response = await fetch("/passengers");

                    if (!response.ok) {
                        throw new Error("Не удалось загрузить список");
                    }

                    const passengers = await response.json();

                    table.replaceChildren();

                    passengers.forEach(function(passenger) {
                        const row = document.createElement("tr");

                        const values = [
                            passenger.id,
                            passenger.last_name,
                            passenger.first_name,
                            passenger.middle_name,
                            passenger.birth_date,
                            passenger.telephone,
                            passenger.email,
                            passenger.sex
                        ];

                        values.forEach(function(value) {
                            const cell = document.createElement("td");
                            cell.textContent = value ?? "";
                            row.appendChild(cell);
                        });

                        table.appendChild(row);
                    });

                } catch (error) {
                    message.textContent = "Ошибка загрузки: " + error.message;
                    message.style.color = "red";
                }
            }

            loadPassengers();
        </script>
    </body>
    </html>
    """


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