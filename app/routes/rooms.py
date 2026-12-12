from fastapi import APIRouter, Request, Form, Depends, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

import models
from database import get_db
from app.templating import templates

router = APIRouter(prefix="/rooms", tags=["Rooms"])


@router.get("/", response_class=HTMLResponse)
def list_rooms(request: Request, db: Session = Depends(get_db)):
    rooms = db.query(models.Room).all()
    return templates.TemplateResponse(
        request=request,
        name="rooms.html",
        context={"rooms": rooms, "active_page": "rooms"},  # <-- Yahan add ki hai
    )


@router.post("/add")
def add_room(
    room_number: str = Form(...),
    room_type: str = Form(...),
    price_per_night: int = Form(...),
    db: Session = Depends(get_db),
):
    room = models.Room(
        room_number=room_number,
        room_type=room_type,
        price_per_night=price_per_night,
    )
    db.add(room)
    db.commit()
    return RedirectResponse(url="/rooms", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/toggle/{room_id}")
def toggle_room_availability(room_id: int, db: Session = Depends(get_db)):
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if room:
        room.is_available = not room.is_available
        db.commit()
    return RedirectResponse(url="/rooms", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/delete/{room_id}")
def delete_room(room_id: int, db: Session = Depends(get_db)):
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if room:
        db.delete(room)
        db.commit()
    return RedirectResponse(url="/rooms", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/edit/{room_id}", response_class=HTMLResponse)
def edit_room_page(request: Request, room_id: int, db: Session = Depends(get_db)):
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if not room:
        return RedirectResponse(url="/rooms", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(
        request=request,
        name="edit_room.html",
        context={"room": room, "active_page": "rooms"},
    )


@router.post("/edit/{room_id}")
def update_room(
    room_id: int,
    room_number: str = Form(...),
    room_type: str = Form(...),
    price_per_night: int = Form(...),
    is_available: bool = Form(False),
    db: Session = Depends(get_db),
):
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if room:
        room.room_number = room_number
        room.room_type = room_type
        room.price_per_night = price_per_night
        room.is_available = is_available
        db.commit()
    return RedirectResponse(url="/rooms", status_code=status.HTTP_303_SEE_OTHER)