from fastapi import APIRouter, Request, Form, Depends, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

import models
from database import get_db
from app.templating import templates

router = APIRouter(prefix="/guests", tags=["Guests"])


@router.get("/", response_class=HTMLResponse)
def list_guests(request: Request, db: Session = Depends(get_db)):
    guests = db.query(models.Guest).all()
    return templates.TemplateResponse(
        request=request,
        name="guests.html",
        context={"guests": guests, "active_page": "guests"},
    )


@router.post("/add")
def add_guest(
    full_name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db),
):
    guest = models.Guest(full_name=full_name, phone=phone, email=email)
    db.add(guest)
    db.commit()
    return RedirectResponse(url="/guests", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/delete/{guest_id}")
def delete_guest(guest_id: int, db: Session = Depends(get_db)):
    guest = db.query(models.Guest).filter(models.Guest.id == guest_id).first()
    if guest:
        db.delete(guest)
        db.commit()
    return RedirectResponse(url="/guests", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/edit/{guest_id}", response_class=HTMLResponse)
def edit_guest_page(request: Request, guest_id: int, db: Session = Depends(get_db)):
    guest = db.query(models.Guest).filter(models.Guest.id == guest_id).first()
    if not guest:
        return RedirectResponse(url="/guests", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(
        request=request,
        name="edit_guest.html",
        context={"guest": guest},
    )


@router.post("/edit/{guest_id}")
def update_guest(
    guest_id: int,
    full_name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db),
):
    guest = db.query(models.Guest).filter(models.Guest.id == guest_id).first()
    if guest:
        guest.full_name = full_name
        guest.phone = phone
        guest.email = email
        db.commit()
    return RedirectResponse(url="/guests", status_code=status.HTTP_303_SEE_OTHER)