# Portal WiFi

#### Video Demo: https://youtu.be/IPfwTdPTF7A
#### Description:

This is the final project for the CS50x Course. 

The project is an MVP of a Wi-Fi captive portal for small-medium companies to better understand their customers and improve marketing opportunities. Includes dynamic stylization for both the portal and dashboard, making the product personalized and more in sync with the business identity. Furthermore, the dashboard has metrics for data analysis and consumer pattern recognition with additional data exports in csv.  

## Features

### WiFi - Captive Portal

#### How it works:

The login page requires a valid phone number, a terms of service and privacy policy acceptance and in the future a google login with google auth 2.0. After the form submition the phonenumber is normalized and validated, and so is the email provided from the mockup google_auth function. 

When all the steps mentioned are completed with success, the program calls the auth_lead_omada function that simulates the actual authentication JSON format for the omada controller API and returns a response also in the actual format the API would return. If the authentication is successfully completed, the program creates and stores the visit and if it's the first visit it also creates the lead in the database.

####  WiFi Login - Flow Chart

```mermaid
---
config:
  layout: fixed
---
flowchart TB
 subgraph auth["Authentication"]
    direction TB
        phone["Phone validation"]
        postLogin@{ label: "HTTP POST<br>app.post('/login')" }
        google["Google Auth (mockup)"]
        omada["Auth Omada"]
  end
 subgraph leadFlow["Persistence"]
    direction TB
        leadExists{"Lead exists?"}
        createLead["Create lead"]
        firstVisit["CREATE VISIT"]
  end
    getRoot@{ label: "HTTP GET<br>app.get('/')" } --> form["Render form"]
    form --> postLogin
    postLogin --> phone & google
    phone --> omada
    google --> omada
    omada --> leadExists
    leadExists -- No --> createLead
    leadExists -- Yes --> firstVisit
    createLead --> firstVisit
    success["Render<br>success.html"] --> wifi["WiFi access"]
    wifi -. Production only .- production["Only when in production"]
    firstVisit --> success

    postLogin@{ shape: rect}
    getRoot@{ shape: rect}
```

### Admin Login

#### How it works:

The admin login is a login feature that requires an email input and a password input. When the form is submitted the email is normalized and then both password and email are validated against the stored admins credentials in the database. The password is stored as a Argon2 hash for security. When the authentication is successfull the program stores a value in a signed cookie so that the dashboard API routes can check if the user is authenticated.

#### Admin Login - Flow Chart

```mermaid
---
config:
  layout: fixed
---
flowchart TB
 subgraph auth["Authentication"]
    direction TB
        phone["Hash Verification"]
        postLogin@{ label: "HTTP POST<br>app.post('/admin/login')" }
        google["Email Validation"]
        omada["Signed Cookie"]
  end
    getRoot@{ label: "HTTP GET<br>app.get('/admin/login')" } --> form["Render form"]
    form --> postLogin
    postLogin --> phone & google
    phone --> omada
    google --> omada
    omada --> success@{ label: "Redirect<br>app.get('/dashboard')" }

    postLogin@{ shape: rect}
    getRoot@{ shape: rect}
    success@{ shape: rect}
    style auth fill:#424242
```

### Dashboard

The dashboard is the page where the magic happens for the business owner's. It's where they have access to the metrics for daily visit, visits this week, visits today and charts for data analytics. Another great feature is the export feature, where the user can export the lead's data in a csv format for remarketing campaings.

Security:

- Use of signed cookie session for permission verification
- Authentication using email and argon2 hash password.

Subsections:

Home - Overview of statistics and navigation shorcuts

Leads - Customer information, dynamic search and visit history

Export - CSV generation and download

Metrics - Interactive charts using chart.js for measurable historic activity of customers:
     - Accesses by hour of the current day
     - Accesses by day of the current week
     - Accesses by day of the current month
     - Accesses by month of the current yaer

## Explaining files:

The main architecture can be described as a modularized monolith because it is not quite a layer architecture but it is fairly modular and separated by purpose.


### app/crud/

The crud directory has all the files used for sqlalchemy crud operations to make changes easy and prevent bloat on the main logic file.

These files are separated by the ORM class their statements are used on, so crud/lead.py has the crud statements for the Lead class and so on.

### app/db/database.py

This is the file used for the configuration of the sqlalchemy engine and asynchronous session maker. Sqlalchemy uses an engine that is basically an interface where the program can translate python code into sql statements, the way this framework talks to the database is through transactions called sessions and that is where the async session maker comes. Each session is a working unit of the database meaning it has all the information necessary such as the all the models used and every statement used. It opens a connection with the database when necessary and only commits the changes when everything works, so that common erros are prevented by rolling back the changes.

### app/models/

This directory contains all the files defining Sqlalchemy ORM classes, these classes correspond to the database tables and are responsible for alowing easier data operations using object oriented programing notions. 

### app/static/css/styles.css

Responsible for all of the program's stylization.

### app/static/js/main.js

Responsible for the main JavaScript scripts such as fetching data for searching features and manipulating DOM to display the lead's table.

### templates

Templates directory is responsible for all the html templates used with Jinja2. The base html template is used for the base wifi login structure, the login and success templates build on top of it and the other templates are complete pages.

### main.py

This is the main logic file containing all the routes, authentication functions, validation, normalization and middleware.

Main content:

- Starlette signed cookie session middleware;

- Password hashing using pwdlib with Argon2 criptography, with support for future better hashes;

- Email validation and normalization using email-validator lib;

- Phone number validation and normalization using phonenumbers lib;

- Mockup google auth function (this is going to be the actual google auth 2.0 API call in the future, in this MVP it just generates a random email and name for the lead)

- Query functions (uses a session from sqlalchemy and statements from the /crud directory to perform crud actions inside the database):
  - create_lead -> creates a lead and the first visit;
  - create_visit -> creates a new visit;
  - lead_exists -> checks if lead already exists inside the database;
  - select_all -> gets all leads in the database for that specific user(client/admin);
  - select_total -> gets all the simple metrics for the dashboard such as number of: total leads, total visits, visits today and visits this week.
  - search -> gets all leads that correspond to the search_term
  - lead_visits -> gets all visits from one specific lead
  - get_user_by_email -> gets the user that has that email registered
  - get_user_by_id -> gets the user that has that id
  - get_version_by_id -> gets the session version using the id
  - update_session_version

- Functions for Authentication:

  - google_auth
  - auth_user
  - auth_lead_omada

- Functions for Validation:

  - phone_validation
  - password_hashning
  - check_and_normalize_email



## Explaining why:


### Jinja2 

I decided to use jinja2 for 3 main reasons:

- Familiarity because we used it in the course
- Allows me to reuse base templates that better organize and structure the html
- Allows me to insert information such as database leads into the table on page load without Javascript (after page load I still need to use Javascript to fetch information from the database and manipulate DOM)

### Why not React or Vue?

I decided to do it with the base of web development simply because I like to understand everything I code and it would take a long time for me to properly learn either one.

### Why Python?

I thought about using nuxt.js or next.js but for the same reason I decided to not use Vue or React, I also decided its better to use something I know and am proficient at. Furthermore, python has some amazing libraries such as pwdlib for hashes phonenumber for phone number valdation and normalization, and email-validator for validation and normalization of email addresses.

### Why use FastAPI and SQLAlchemy instead of Django?

I decided to use FastAPI and SQLAlchemy because they are more modular and require that I build most of the logic myself. For example, in Django there is already authentication, templates, forms, admin, but with my approach I had to make all of these myself and learn about all of the building blocks. 

Additionally, I also wanted a backend that was more explicit, so future versions can add on top of it and a database interface framework that could be easily aplicable to future database migrations without changing too much code. 

### Why MySQL? 

I opted for MySQL because it is a free database that has tools such as MySQL Workbench that help tremendously while creating the tables and their relationships.


## Tech Stack:

<p align="center">
    <a href="https://www.python.org/" target="_blank"><img src="https://skillicons.dev/icons?i=python" alt="Python"/></a>
    <a href="https://html.spec.whatwg.org/" target="_blank"><img src="https://skillicons.dev/icons?i=html" alt="HTML" /></a>
    <a href="https://www.w3.org/Style/CSS/" target="_blank"><img src="https://skillicons.dev/icons?i=css" alt="CSS" /></a>
    <a href="https://getbootstrap.com/" target="_blank"><img src="https://skillicons.dev/icons?i=bootstrap" alt="Bootstrap" /></a>
    <br>
    <a href="https://tc39.es/ecma262/" target="_blank"><img src="https://skillicons.dev/icons?i=js" alt="JavaScript" /></a>
    <a href="https://fastapi.tiangolo.com/" target="_blank"><img src="https://skillicons.dev/icons?i=fastapi" alt="FastAPI" /></a>
    <a href="https://www.mysql.com/" target="_blank"><img src="https://skillicons.dev/icons?i=mysql" alt="MySQL" /></a>
</p>

## How to use it:

### Setup the database

Open mysql and run the "full_db_setup.sql" script 

### Setup the administrator creation

```powershell
.\.venv\Scripts\python.exe -m scripts.create_admin
```

The password requires at leats 15 characters

For the database url if the password contains special characters they should be encoded, for example, '@' should become '%40'

### Setup .env

You need to set the SECRET_KEY and DATABASE_URL for the application to work using .env.example as an example.

### Create the virtual enviroment

```powershell
python -m venv .venv
```

### Install every dependency
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Start the application

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

URLS for accessing the application locally:

Captive portal -> http://127.0.0.1:8000/

Admnistrator login -> http://127.0.0.1:8000/admin/login

Dashboard -> http://127.0.0.1:8000/dashboard

## Disclaimer:

AI was used to research, debug and to help with syntax through all the development. All code snippets used in the code that were copied entirely or copied and modified from AI are commented properly as well as code that was copied from other sources such as stackoverflow or other documentations from the frameworks.

No AI was used to write this README.md except inside the https://mermaid.ai/ app where it was used briefly to help better organize the already finished flow chart. AI was used to review the content for missing feature citations/explanations.

AI assisted me with the production of the video script, slides and video editing.

If you are a fellow CS50 student you are free to use my project for inspiration or even as a case study, but I advise you to not copy it or big chunks of it because plagiarism is reason to terminate all of your certificates from HarvardX. Let's please keep the honesty.

## Author

Eduardo Carvalho
