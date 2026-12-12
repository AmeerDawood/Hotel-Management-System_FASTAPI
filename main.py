from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import models
from database import engine, get_db
from app.routes import rooms, guest, bookings
from app.templating import templates

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Hotel Booking CRUD")

app.include_router(rooms.router)
app.include_router(guest.router)
app.include_router(bookings.router)


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    rooms_list = db.query(models.Room).all()
    guests_list = db.query(models.Guest).all()
    bookings_list = db.query(models.Booking).all()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "active_page": "dashboard",
            "total_rooms": len(rooms_list),
            "available_rooms": sum(1 for r in rooms_list if r.is_available),
            "total_guests": len(guests_list),
            "total_bookings": len(bookings_list),
            "recent_bookings": bookings_list[-5:][::-1],
        },
    )