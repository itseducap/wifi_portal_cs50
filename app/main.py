# AI disclosure:

# I used ChatGPT as a learning assistant to understand FastAPI, Jinja2,
# request objects, debbuging, and general backend syntax

# Use case example: "What is the Request from FastAPI and when should I use it?"
# or
# "How do i render a template using Jinja2 and FastAPI?"

# most AI use cases were explanation questions for my doubts after reading the documentation on external libraries or python syntax

# ChatGPT (OpenAI) helped debug and implement the logic
# for preserving WiFi parameters after failed login attempts.

from fastapi import FastAPI, Request, Form, Query, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.encoders import jsonable_encoder
import random

import csv
from io import StringIO

# AI helped me with using annotated
from typing import Annotated

# AI helped me use BaseModel for data validation
from pydantic import BaseModel

from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import phonenumbers

# For password hashing
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from sqlalchemy.exc import SQLAlchemyError, IntegrityError, OperationalError

import asyncio

# For Session
import itsdangerous
from starlette.middleware import Middleware
from starlette.middleware.sessions import SessionMiddleware

# For environment credentials
import os
from dotenv import load_dotenv

from email_validator import EmailNotValidError, validate_email

# Classes and functions used for sqlachemy
from app.models.lead import Lead
from app.models.user import User
from app.models.visit import Visit
from app.crud.lead import select_all_query, search_query, count_total_leads, get_lead_id, select_all_execept_id_query
from app.crud.visits import lead_visits_query, count_total_visits, count_visits_today, count_visits_week, count_visits_by_day_of_week, count_visits_by_day_of_month, count_visits_by_month_of_year, count_visits_by_hour
from app.crud.user import get_user_id_stmt, get_user_email_stmt, get_version_id_stmt
from app.db.database import async_session

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

#TODO: Change http_only to True when in production
middleware =  [Middleware(SessionMiddleware,session_cookie="session_user", secret_key= SECRET_KEY, max_age = 3600, https_only=False)]

if SECRET_KEY is not None:
    app = FastAPI(middleware=middleware)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory=["app/templates", "app/static/resources/images"])

password_hash = PasswordHash((Argon2Hasher(),))






# |------------------------------------------------------------------|
# |---------------------- HELPERS/FUNCTIONS -------------------------|
# |------------------------------------------------------------------|

async def export_leads_csv(user_id: int):
    async with async_session() as session:
        result = await session.execute(select_all_execept_id_query(user_id))

        #AI helped with the csv and StringIO syntax
        with StringIO() as output:
            writer = csv.writer(output)

            # Write column names
            writer.writerow(result.keys())

            # Write database records
            writer.writerows(result)

            return Response(
            content=output.getvalue().encode("utf-8-sig"),
            media_type="text/csv",
            headers={
                "Content-Disposition": 'attachment; filename="leads.csv"'
            }
        )

# |------------------------------------------------------------------|
# |------------------------- VALIDATION -----------------------------|
# |------------------------------------------------------------------|


def password_hashing (password):
    hash = password_hash.hash(password)

    return hash

# Adapted from https://pypi.org/project/email-validator/
# Function to validate the email and normalize
def check_and_normalize_email(email: str) -> dict:
    try:

        email_info = validate_email(email, check_deliverability=False)

        email_normalized = email_info.normalized

        return {"email": email_normalized, "error": None}

    except EmailNotValidError as e:

        return {"email": None, "error": str(e)}

# Function for validation and normalization of phonenumbers | Chat gpt helped me understand how type hints and type annotations work
def phone_validation (phone: str) -> str | None:

    try:
        parsed_number = phonenumbers.parse(phone, "BR")
        valid_number = phonenumbers.is_valid_number(parsed_number)

        if valid_number:
            # AI helped with syntax
            return phonenumbers.format_number(parsed_number,phonenumbers.PhoneNumberFormat.E164)

    except phonenumbers.NumberParseException:
        return None



# |------------------------------------------------------------------|
# |----------------------- AUTHENTICATION ---------------------------|
# |------------------------------------------------------------------|



# This function is going to actually get data from google auth2.0 in the future
# For the MVP it is just a random name generator + returns true for valid
def google_auth() -> dict:
    #lists of fake names
    first_names = ["Eduardo", "David", "Mary", "Chad", "Taylor", "Monica", "Chandler", "Ross"]
    last_names = ["Silva", "Bing", "Geller", "Green", "Tribiani", "Buffet"]

    first_name  = random.choice(first_names)
    # AI helped with random.choice
    name = f"{first_name}" + " " + f"{random.choice(last_names)}"
    email = f"{first_name}" + "@gmail.com"
    valid = True
    return ({"name": name, "email": email, "valid": valid})

# Function to check user authorization
async def auth_user(request: Request):
    try:
        user_id = request.session.get("user_id")
        session_version = request.session.get("session_version")
        if user_id and session_version is not None:
            user = await get_user_by_id(user_id, session_version)
            if user:
                if user.is_active == True:
                    return user_id
        request.session.clear()
    except SQLAlchemyError:
        raise HTTPException (
            status_code=503,
            detail="Service temporarily unavailable"
        )

# TODO: change to real omada API call in the future
def auth_lead_omada(client_params: dict):
    try:
        if client_params["clientMac"] is None or client_params["clientIp"] is None or client_params["apMac"] is None or client_params["ssidName"] is None or client_params["radioId"] is None:
            return {"errorCode": 503}
        response = {
            "errorCode": 0
        }
        return response
    except KeyError:
        return {
            "errorCode": 503
        }


# |------------------------------------------------------------------|
# |----------------------- QUERY FUNCTIONS --------------------------|
# |------------------------------------------------------------------|

# Function that gets the User object using the email
async def get_user_by_email(email: str):
    async with async_session() as session:
        result = await session.execute(get_user_email_stmt(email))
        user = result.scalar_one_or_none()
    return user

# Function that gets the User object using the id
async def get_user_by_id(id: int, version: int):
    async with async_session() as session:
        result = await session.execute(get_user_id_stmt(id, version))
        user = result.scalar_one_or_none()
    return user

# Function that gets the version of the session from the database using the user id
async def get_version_by_id(id: int):
    async with async_session() as session:
        try:
            result = await session.execute(get_version_id_stmt(id))
            version = result.scalar_one_or_none()
        except SQLAlchemyError:
            raise HTTPException (
                status_code=503,
                detail="Service temporarily unavailable"
            )
    return version

# Function that updates de session's version in the database
async def update_session_version(id: int, session_version:int):
    async with async_session() as session:
        try:
            result = await session.execute(get_user_id_stmt(id, session_version))
            user = result.scalar_one_or_none()
            user.session_version += 1
            await session.commit()
        except SQLAlchemyError:
            raise HTTPException (
                status_code=503,
                detail="Service temporarily unavailable"
            )


# Function that gets data for chart_by_day
async def get_chart_data_by_day(user_id: int) -> list:
    counts = []
    async with async_session() as session:
        try:
            for day in range(7):
                result = await session.execute(count_visits_by_day_of_week(user_id, day))
                counts.append(result.scalar_one())
                
        except SQLAlchemyError:
            raise HTTPException (
                status_code=503,
                detail="Service temporarily unavailable"
            )
    return counts

# Function that gets data for chart_by_day
async def get_chart_data_by_day_of_month(user_id: int) -> dict:
    counts = []
    today = datetime.now(ZoneInfo("America/Sao_Paulo")).day
    async with async_session() as session:
        try:
            for day in range(today):
                result = await session.execute(count_visits_by_day_of_month(user_id, day))
                counts.append(result.scalar_one_or_none())
        except SQLAlchemyError:
            raise HTTPException (
                status_code=503,
                detail="Service temporarily unavailable"
            )
        return counts

# Function that gets data for chart_by_hour
async def get_chart_data_by_hour(user_id: int) -> dict:
    counts = []
    now_hour = datetime.now(ZoneInfo("America/Sao_Paulo")).hour
    async with async_session() as session:
        try:
            for hour in range(now_hour + 1):
                result = await session.execute(count_visits_by_hour(user_id, hour))
                counts.append(result.scalar_one_or_none())
        except SQLAlchemyError:
            raise HTTPException (
                status_code=503,
                detail="Service temporarily unavailable"
            )
        return counts

# Function that gets data for chart_by_month
async def get_chart_data_by_month(user_id: int) -> dict:
    counts = []
    this_month = datetime.now(ZoneInfo("America/Sao_Paulo")).month
    async with async_session() as session:
        try:
            for month in range(1, this_month + 1):
                result = await session.execute(count_visits_by_month_of_year(user_id, month))
                counts.append(result.scalar_one_or_none())
        except SQLAlchemyError:
            raise HTTPException (
                status_code=503,
                detail="Service temporarily unavailable"
            )
        return counts

# Function that creates a lead and a first visit
async def create_lead (request: Request, *, google_data: dict, phone: str, user_id: int, ssid: str, mac: str, tos_accepted_at: datetime, visit_metadata: dict | None):
    name = google_data["name"]
    email = google_data["email"]
    async with async_session() as session:
        try:
            # AI helped with session.add and session.flush syntax
            lead = Lead(name = name, email = email, phone = phone, user_id = user_id)
            session.add(lead)

            await session.flush()

            created_at = datetime.now(timezone.utc)
            first_visit = Visit(ssid = ssid, mac = mac, tos_accepted_at = tos_accepted_at, created_at = created_at, visit_metadata = visit_metadata, lead_id = lead.id)
            session.add(first_visit)
            await session.commit()
            return
        except IntegrityError:
            await session.rollback()
            request.session["lead_error"] = "Unable to login with these informations"
            return RedirectResponse(url="/", status_code=303)
        except SQLAlchemyError as e:
            print(e)
            await session.rollback()
            request.session["lead_error"] = "Unable to complete your request. Try again later"
            return RedirectResponse(url="/", status_code=303)


# Function that creates a visit
async def create_visit(request: Request, ssid: str, mac: str, tos_accepted_at: datetime, visit_metadata, lead_id: int):
    async with async_session() as session:
        try:
            created_at = datetime.now(timezone.utc)
            # AI helped with session.add syntax
            visit= Visit(ssid = ssid, mac = mac, tos_accepted_at = tos_accepted_at, created_at = created_at, visit_metadata = visit_metadata, lead_id = lead_id)
            session.add(visit)
            await session.commit()
        #AI helped with exception
        except IntegrityError:
            await session.rollback()
            request.session["lead_error"] = "Unable to login with these informations"
            return RedirectResponse(url="/", status_code=303)

        except SQLAlchemyError:
            await session.rollback()
            request.session["lead_error"] = "Unable to complete your request. Try again later"
            return RedirectResponse(url="/", status_code=303)

# Function that gets the lead if it exists
async def lead_exists(request: Request, phone: str, user_id: int) -> int | None:
    async with async_session() as session:
        try:
            result = await session.execute(get_lead_id(phone, user_id))
            lead_id = result.scalar_one_or_none()

        except IntegrityError:
            await session.rollback()
            request.session["lead_error"] = "Unable to login with these informations"
            return RedirectResponse(url="/", status_code=303)

        except SQLAlchemyError as e:
            print(e)
            await session.rollback()
            request.session["lead_error"] = "Unable to complete your request. Try again later"
            return RedirectResponse(url="/", status_code=303)

    return lead_id

# Function that selects all leads
async def select_all(user_id):
    async with async_session() as session:
        result = await session.execute(select_all_query(user_id))
        leads = result.mappings().all()
        return leads

# Function that gets all the simple metrics for the dashboard
async def select_total(user_id: int):
    async with async_session() as session:
        result  = await session.execute(count_total_leads(user_id))
        clients = result.scalar_one()

        result = await session.execute(count_total_visits(user_id))
        visits = result.scalar_one()

        result = await session.execute(count_visits_today(user_id))
        today = result.scalar_one()

        result = await session.execute(count_visits_week(user_id))
        week = result.scalar_one()

        total = {"clients": clients, "visits": visits, "today": today, "week": week}
        return total


# Function that gets leads based on the user search
async def search(search_term, user_id):
    async with async_session() as session:
        result = await session.execute(search_query(search_term, user_id))
        leads = result.mappings().all()
        return leads

# Function that gets all visits from a specifc lead
async def lead_visits(lead_id, user_id):
    async with async_session() as session:
        result = await session.execute(lead_visits_query(lead_id, user_id))
        visits = result.mappings().all()
        return visits



# |------------------------------------------------------------------|
# |-------------------- OPEN ROUTES/ENDPOINTS -----------------------|
# |------------------------------------------------------------------|


# response_class tip from FastAPI documentation
# and modification of the FastAPI example for Jinja2 templates
# https://fastapi.tiangolo.com/advanced/templates/#using-jinja2templates
@app.get("/", response_class=HTMLResponse)
def home(request: Request, clientMac: str = Query(default="AA:BB:CC:DD:EE:FF", alias="clientMac"), clientIp: str = Query(default="123", alias="clientIp"), apMac: str = Query(default="BB:CC:DD:EE:FF:GG", alias="apMac"), ssidName: str = Query(default="Soluna - WiFi", alias="ssidName"),  t: int = Query(default=12, alias="t"), radioId: int = Query(default=0, alias="radioId"), site: str = Query(default="https://aaaaaa.com.br", alias="site"), redirectUrl: str = Query(default="https://harvard.edu", alias="redirectUrl")):
    client = {"id": 1, "name": "Soluna", "subname": "Café & Bistrô", "image_id": "soluna", "primary_color": "#512828", "secondary_color": "white", "text-color": "white"}
    logo_path = "/static/resources/images/" + client["image_id"] + ".svg"
    error = request.session.pop("lead_error", None)
    # render login page
    # A failed login redirects to / without the original access point parameters.
    if not error or request.query_params or "client_params" not in request.session:
        request.session["client_params"] = {
            "clientMac": clientMac,
            "clientIp": clientIp,
            "apMac": apMac,
            "ssidName": ssidName,
            "t": t,
            "radioId": radioId,
            "site": site,
            "redirectUrl": redirectUrl
        }
    
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context= {"client_name": client["name"], "client_subname": client["subname"], "logo": logo_path, "primary_color": client["primary_color"], "secondary_color": client["secondary_color"], "text_color": client["text-color"], "error": error}
    )

@app.get("/admin/login", response_class=HTMLResponse)
def admin_login(request: Request):
    error = request.session.pop("login_error", None)
    return templates.TemplateResponse(
        request=request,
        name="admin_login.html",
        context= {"primary_color": "#512828", "secondary_color": "white", "text_color": "white", "error": error}
    )


# |------------------------------------------------------------------|
# |--------------- AUTHENTICATION ROUTES/ENDPOINTS ------------------|
# |------------------------------------------------------------------|

# ChatGPT made this class to help with validation
class LoginRequest(BaseModel):
    phone: str
    tos: bool | None = None

# ChatGPT helped me get the syntax for Form helper from FastAPI
@app.post("/login", response_class=HTMLResponse)
async def login(request: Request, data: Annotated[LoginRequest, Form()]):
    try:
        client = {"id": 1, "name": "Soluna", "subname": "Café & Bistrô", "image_id": "soluna", "primary_color": "#512828", "secondary_color": "white", "text-color": "white", "timezone": "America/Sao_Paulo"}
        logo_path = "/static/resources/images/" + client["image_id"] + ".svg"
        parsed_phone = phone_validation(data.phone)
        google_auth_response = google_auth()
        user_id = client["id"]

        client_params = request.session.get("client_params")

        if client_params is None:
            request.session["lead_error"] = "Something went wrong, try again"
            return RedirectResponse(url="/", status_code=303)

        if (parsed_phone and google_auth_response["valid"] and data.tos == 1):

            # Check if lead exists
            lead_id = await lead_exists(request, parsed_phone, user_id)

            # AI made this snippet
            # Check if it returned an error
            if isinstance(lead_id, RedirectResponse):
                return lead_id

            ssid = client_params["ssidName"]
            mac = client_params["clientMac"]
            redirect_url = client_params["redirectUrl"]

            # Used AI for timezone
            tos_accepted_at = datetime.now(timezone.utc)   

            auth_error = auth_lead_omada(client_params)
            if auth_error["errorCode"] != 0:
                request.session["lead_error"] = "Authentication failed"
                return RedirectResponse(url="/", status_code=303)

            # Checks if the
            # AI helped with the use of error_reponse to catch the errors from the helpers
            if lead_id:
                error_reponse = await create_visit(request,ssid, mac, tos_accepted_at, None, lead_id)
            else:
                error_reponse = await create_lead(
                    request,
                    google_data = google_auth_response,
                    phone=parsed_phone,
                    user_id=user_id,
                    ssid=ssid,
                    mac=mac,
                    tos_accepted_at=tos_accepted_at,
                    visit_metadata={"extra_info": "First Access"}
                    )
            # Returns error if any
            if error_reponse is not None:
                return error_reponse

            # Renders the templates
            return templates.TemplateResponse(
                    request=request,
                    name="success.html",
                    context= {"client_name": client["name"], "client_subname": client["subname"], "logo": logo_path, "primary_color": client["primary_color"], "secondary_color": client["secondary_color"], "text_color": client["text-color"], "error": None, "redirect_url": redirect_url}
                    )
        
        else:
            # Redirect to login page with error if the tos is omitted
            if not data.tos:
                request.session["lead_error"] = "Authentication failed"
                return RedirectResponse(url="/", status_code=303)
            
            # Render error in login page if phone is invalid
            request.session["lead_error"] = "Invalid phone number"
            return RedirectResponse(url="/", status_code=303)
        
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail= "Service temporarily unavailable"
        )

@app.post("/admin/login", response_class=HTMLResponse)
async def admin_login_post(request: Request, email: str = Form(...), password: str = Form(...)):
    try:
        # AI helped optimize validation flow
        normalized_email = check_and_normalize_email(email)
        if normalized_email["email"]:
            try:
                # Get user using email
                user = await get_user_by_email(normalized_email["email"])
                # Verify if user exists and if the password is correct
                if user and password_hash.verify(password, user.password):
                    if user.is_active == True:
                        # Get the session version
                        session_version = await get_version_by_id(user.id)
                        if session_version is not None:
                            request.session.clear()
                            request.session["user_id"] = user.id
                            request.session["session_version"] = session_version
                            # AI helped with status_code=303 to use method get
                            return RedirectResponse(url="/dashboard", status_code=303)
            except SQLAlchemyError:
                raise
            except Exception:
                request.session["login_error"] = "Invalid credentials"
                return RedirectResponse(url="/admin/login", status_code=303)
        request.session["login_error"] = "Invalid credentials"
        return RedirectResponse(url="/admin/login", status_code=303)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail= "Service temporarily unavailable"
        )





# |------------------------------------------------------------------|
# |---------------- PROTECTED ROUTES/ENDPOINTS ----------------------|
# |------------------------------------------------------------------|



@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user_id: int = Depends(auth_user)):
    try:
        # Returns to login page in case of invalid/absent authorization
        if not user_id:
            #AI helped with status_code
            request.session["login_error"] = "Log in again"
            return RedirectResponse(url="/admin/login", status_code=303)
        client = {"name": "Soluna", "subname": "Café & Bistrô", "id": "soluna", "primary_color": "#541a17", "secondary_color": "white", "text-color": "white"}
        logo_path = "/static/resources/images/" + client["id"] + ".svg"
        # created with sqlalchemy's syntax help from AI
        # gets all the leads from database
        leads = await select_all(user_id)
        total = await select_total(user_id)
        chart_data_by_day = await get_chart_data_by_day(user_id)
        chart_data_by_day_of_month = await get_chart_data_by_day_of_month(user_id)
        chart_data_by_hour = await get_chart_data_by_hour(user_id)
        chart_data_by_month = await get_chart_data_by_month(user_id)


        # Renders dashboard page
        return templates.TemplateResponse(
            request=request,
            name="dashboard.html",
            context= {"client_name": client["name"], 
                      "client_subname": client["subname"], 
                      "logo": logo_path, 
                      "primary_color": client["primary_color"], 
                      "secondary_color": client["secondary_color"], 
                      "text_color": client["text-color"], 
                      "error": None, 
                      "leads": leads, 
                      "total": total, 
                      "chart_by_day_labels":["mon","tue","wed","thu","fri","sat","sun"], 
                      "chart_by_day_values": chart_data_by_day , 
                      "chart_by_hour_labels": [f"{hour:02d}:00" for hour in range(24)], 
                      "chart_by_hour_values": chart_data_by_hour,
                      "chart_by_month_labels": ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 
                      "chart_by_month_values": chart_data_by_month,
                      "chart_by_day_of_month_labels": list(range(1, 32)), 
                      "chart_by_day_of_month_values": chart_data_by_day_of_month}
        )
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )

@app.post("/admin/logout", response_class=HTMLResponse)
async def admin_logout(request: Request, user_id: int = Depends(auth_user)):

    # Returns to login page in case of invalid/absent authorization
    if not user_id:
        #AI helped with status_code
        request.session["login_error"] = "Log in again"
        return RedirectResponse(url="/admin/login", status_code=303)
    session_version = request.session.get("session_version")
    # Update session version in the database
    await update_session_version(user_id, session_version)
    request.session.clear()

    # Return login page
    return RedirectResponse(url="/admin/login", status_code=303)


@app.get("/api/leads")
async def search_fetch(request: Request, search_term: str | None = Query(default=None, alias="search"), user_id: int = Depends(auth_user)) -> list[dict]:
    try:
        # Returns to login page in case of invalid/absent authorization
        if not user_id:
            request.session["login_error"] = "Log in again"
            return RedirectResponse(url="/admin/login", status_code=303)
        # Normalize query and response
        json_leads = []
        if not search_term or search_term.isspace():
            leads = await select_all(user_id)
            for lead in leads:
                lead_dict = dict(lead)
                json_leads.append(lead_dict)
            return json_leads

        # Trimmer for external spaces and collapse for internal whitespaces with AI help
        search_term = " ".join(search_term.split())

        error_len = []
        # Check lenght
        if len(search_term) > 100:
            error_len.append({"error": "over_max_length"})
            return error_len

        # Get leads using search term and user id
        leads = await search(search_term, user_id)

        no_result = []

        # Normalizes leads in json format for JavaScript
        if leads:
            for lead in leads:
                lead_dict = dict(lead)
                json_leads.append(lead_dict)
            return json_leads

        no_result.append({"error": "no_result"})
        return no_result

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )


@app.get("/api/history")
async def history_fetch(request: Request, lead_id: int | None = Query(default=None, alias="lead_id"), user_id: int = Depends(auth_user)) -> list[dict]:
    try:
        # Returns to login page in case of invalid/absent authorization
        if not user_id:
            request.session["login_error"] = "Log in again"
            return RedirectResponse(url="/admin/login", status_code=303)

        json_visits = []

        # Returns error if lead_id is absent
        if not lead_id:
            json_visits.append({"error": "Invalid id"})
            return json_visits

        # Gets all visits from database
        visits = await lead_visits(lead_id, user_id)

        # Normalize for json format for JavaScript
        if visits:
            for visit in visits:
                visit_dict = dict(visit)
                # Put tizinfo as utc because this metadata is not stored in the database, just the datatime.
                visit_dict["created_at"] = visit_dict["created_at"].replace(tzinfo=timezone.utc)
                # Then treat it as Sao Paulo's timezone to change the time correctly 
                visit_dict["created_at"] = visit_dict["created_at"].astimezone(ZoneInfo("America/Sao_Paulo"))
                # Then get rid of tzinfo for the database store
                visit_dict["created_at"] = visit_dict["created_at"].replace(tzinfo=None)
                json_visits.append(visit_dict)
            return json_visits

        json_visits.append({"error": "Invalid id"})
        return json_visits
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )
@app.get("/admin/export")
async def export_leads(request: Request, user_id: int = Depends(auth_user)) -> Response:
    if not user_id:
        request.session["login_error"] = "Log in again"
        return RedirectResponse(url="/admin/login", status_code=303)
    try:
        return await export_leads_csv(user_id)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )


