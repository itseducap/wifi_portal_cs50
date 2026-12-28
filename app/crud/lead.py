from sqlalchemy import select, and_, or_ , func, insert
from sqlalchemy.exc import SQLAlchemyError
from app.models.lead import Lead
from app.models.visit import Visit

from fastapi import HTTPException

# adapted from https://docs.sqlalchemy.org/en/20/orm/quickstart.html#simple-select

# ChatGPT helped implement automatic escaping of SQL
# wildcard characters in the search functionality.

def select_all_query(user_id: int):
    try:
        stmt = select(
            Lead.email,
            Lead.name,
            Lead.phone,
            Lead.id
        ).where(Lead.user_id == user_id)
        return stmt
    
    except SQLAlchemyError:
        return HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )

def select_all_execept_id_query(user_id: int):
    try:
        stmt = select(
            Lead.email,
            Lead.name,
            Lead.phone
        ).where(Lead.user_id == user_id)
        return stmt
    
    except SQLAlchemyError:
        return HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )

def search_query(search_term: str, user_id: int):
    try:
        stmt = select(
            Lead.email,
            Lead.name,
            Lead.phone,
            Lead.id
        ).where(
            and_(
                or_(
                    Lead.email.contains(search_term, autoescape=True),
                    Lead.name.contains(search_term, autoescape=True),
                    Lead.phone.contains(search_term, autoescape=True),
                ),
                (Lead.user_id == user_id)
            )
        )
        return stmt
    except SQLAlchemyError:
        return HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )


def count_total_leads(user_id: int):
    try:
        stmt = select(func.count()).where(Lead.user_id == user_id).select_from(Lead)
        return stmt
    except SQLAlchemyError:
        return HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )
    
def get_lead_id(phone: str, user_id: int):
    try:
        stmt = select(Lead.id).where(
            and_(
                Lead.phone == phone,
                Lead.user_id == user_id
            )
        )
        return stmt
    except SQLAlchemyError:
        return HTTPException(
            status_code=503,
            detail="Service temporarily unavailable"
        )