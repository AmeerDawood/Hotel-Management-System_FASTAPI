from datetime import date
from typing import Optional
from fastapi import APIRouter, Request, Form, Depends, status
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

import models
from database import get_db
from app.templating import templates

router = APIRouter(prefix="/bookings", tags=["Bookings"])


def has_booking_conflict(
    db: Session,
    room_id: int,
    check_in: date,
    check_out: date,
    exclude_booking_id: Optional[int] = None,
) -> Optional[str]:
    if check_out <= check_in:
        return "Check-out date must be after check-in date."

    query = db.query(models.Booking).filter(
        models.Booking.room_id == room_id,
        models.Booking.check_in < check_out,
        models.Booking.check_out > check_in,
    )
    if exclude_booking_id is not None:
        query = query.filter(models.Booking.id != exclude_booking_id)

    conflict = query.first()
    if conflict:
        return (
            f"Room is already booked from {conflict.check_in} to {conflict.check_out} "
            f"(Booking #{conflict.id})."
        )
    return None


@router.get("/", response_class=HTMLResponse)
def list_bookings(
    request: Request,
    error: Optional[str] = None,
    db: Session = Depends(get_db),
):
    bookings = db.query(models.Booking).all()
    rooms = db.query(models.Room).all()
    guests = db.query(models.Guest).all()
    return templates.TemplateResponse(
        request=request,
        name="bookings.html",
        context={
            "bookings": bookings,
            "rooms": rooms,
            "guests": guests,
            "error": error,
            "active_page": "bookings",
        },
    )


@router.post("/add")
def create_booking(
    room_id: int = Form(...),
    guest_id: int = Form(...),
    check_in: date = Form(...),
    check_out: date = Form(...),
    db: Session = Depends(get_db),
):
    conflict_msg = has_booking_conflict(db, room_id, check_in, check_out)
    if conflict_msg:
        return RedirectResponse(
            url=f"/bookings?error={conflict_msg}",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    booking = models.Booking(
        room_id=room_id,
        guest_id=guest_id,
        check_in=check_in,
        check_out=check_out,
    )
    db.add(booking)
    db.commit()
    return RedirectResponse(url="/bookings", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/edit/{booking_id}", response_class=HTMLResponse)
def edit_booking_page(
    request: Request,
    booking_id: int,
    error: Optional[str] = None,
    db: Session = Depends(get_db),
):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        return RedirectResponse(url="/bookings", status_code=status.HTTP_303_SEE_OTHER)

    rooms = db.query(models.Room).all()
    guests = db.query(models.Guest).all()
    return templates.TemplateResponse(
        request=request,
        name="edit_booking.html",
        context={
            "booking": booking,
            "rooms": rooms,
            "guests": guests,
            "error": error,
            "active_page": "bookings",
        },
    )


@router.post("/edit/{booking_id}")
def update_booking(
    booking_id: int,
    room_id: int = Form(...),
    guest_id: int = Form(...),
    check_in: date = Form(...),
    check_out: date = Form(...),
    db: Session = Depends(get_db),
):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        return RedirectResponse(url="/bookings", status_code=status.HTTP_303_SEE_OTHER)

    conflict_msg = has_booking_conflict(
        db, room_id, check_in, check_out, exclude_booking_id=booking_id
    )
    if conflict_msg:
        return RedirectResponse(
            url=f"/bookings/edit/{booking_id}?error={conflict_msg}",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    booking.room_id = room_id
    booking.guest_id = guest_id
    booking.check_in = check_in
    booking.check_out = check_out
    db.commit()
    return RedirectResponse(url="/bookings", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/delete/{booking_id}")
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if booking:
        db.delete(booking)
        db.commit()
    return RedirectResponse(url="/bookings", status_code=status.HTTP_303_SEE_OTHER)