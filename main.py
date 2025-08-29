from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form, Body
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import crud, models, schemas
from database import SessionLocal, engine
from auth import get_password_hash, verify_password
from smtp_utils import send_email
from otp_utils import generate_otp, verify_otp
import os
import shutil
import datetime

models.Base.metadata.create_all(bind=engine)
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def create_admin():
    db = SessionLocal()
    admin_username = "yahyabintijjani"
    admin_password = "yahyabintijjani"
    admin_email = "admin@faidah.org"
    admin = crud.get_user_by_username(db, admin_username)
    if not admin:
        hashed = get_password_hash(admin_password)
        admin = models.User(
            username=admin_username,
            name="Admin User",
            email=admin_email,
            password=hashed,
            phone="0000000000",
            is_admin=True
        )
        db.add(admin)
        db.commit()
    db.close()

# --- AUTH ---
@app.post("/signup", response_model=schemas.UserOut)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if crud.get_user_by_email(db, user.email):
        raise HTTPException(status_code=409, detail="Email exists")
    user_count = db.query(models.User).count() + 1
    username = f"faidahyouthmovementofficial{user_count:05d}"
    while crud.get_user_by_username(db, username):
        user_count += 1
        username = f"faidahyouthmovementofficial{user_count:05d}"
    db_user = crud.create_user(db, user, username)
    # Send welcome email
    subject = "Welcome to Faidah Youth Movement"
    message = f"""You are welcome {db_user.name} to the Faidah Youth Movement.
This organisation is for only Tijjaniyya supporters and your username is {db_user.username} and your password is {user.password}. You'll use this to sign-in to Faidah Youth Movement.
Thank you for choosing us."""
    send_email(db_user.email, subject, message)
    return db_user

@app.post("/login")
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, username, password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    crud.update_last_active(db, user.id)
    return {
        "id": user.id, "username": user.username, "email": user.email,
        "is_admin": user.is_admin, "name": user.name, "phone": user.phone,
        "address": user.address, "location_lat": user.location_lat, "location_lng": user.location_lng,
        "avatar_path": user.avatar_path, "last_active": user.last_active
    }

@app.post("/forgot-password")
def forgot_password(email: str = Form(...), db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    otp = generate_otp(email)
    subject = "Faidah Youth Movement OTP"
    message = f"Your OTP code is: {otp}. Use this to reset your password."
    send_email(email, subject, message)
    return {"success": True}

@app.post("/reset-password")
def reset_password(email: str = Form(...), otp: str = Form(...), new_password: str = Form(...), db: Session = Depends(get_db)):
    if not verify_otp(email, otp):
        raise HTTPException(status_code=401, detail="Invalid or expired OTP")
    user = crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.password = get_password_hash(new_password)
    db.commit()
    return {"success": True}

# --- USERS: For Admin Only ---
@app.get("/users", response_model=list[schemas.UserOut])
def get_all_users(admin_id: int, db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    return db.query(models.User).all()

@app.get("/online-users", response_model=list[schemas.UserOut])
def get_online_users(admin_id: int, db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    return crud.get_online_users(db)

# --- PROFILE ---
@app.get("/profile/{user_id}", response_model=schemas.UserOut)
def get_profile(user_id: int, db: Session = Depends(get_db)):
    user = crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.post("/profile/update", response_model=schemas.UserOut)
def update_profile(
    user_id: int = Form(...),
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    address: str = Form(None),
    location_lat: float = Form(None),
    location_lng: float = Form(None),
    file: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    user = crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.name = name
    user.email = email
    user.phone = phone
    user.address = address
    user.location_lat = location_lat
    user.location_lng = location_lng
    if file:
        ext = os.path.splitext(file.filename)[1]
        filename = f"avatar_{user_id}_{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}{ext}"
        filepath = os.path.join("uploads", filename)
        os.makedirs("uploads", exist_ok=True)
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        user.avatar_path = filepath
    db.commit()
    db.refresh(user)
    return user

# --- EVENTS ---
@app.get("/events", response_model=list[schemas.EventOut])
def get_events(db: Session = Depends(get_db)):
    return crud.get_events(db)

@app.get("/events/{event_id}", response_model=schemas.EventOut)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = crud.get_event(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event

@app.post("/events", response_model=schemas.EventOut)
def add_event(event: schemas.EventCreate = Body(...), admin_id: int = Body(...), db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    new_event = crud.create_event(db, event, admin_id=admin.id)
    # Email all users
    users = db.query(models.User).all()
    for user in users:
        send_email(user.email, "New Event", "A new event was added to Faidah Youth Movement. Just do quick and read!")
    return new_event

@app.put("/events/{event_id}", response_model=schemas.EventOut)
def edit_event(event_id: int, event: schemas.EventCreate = Body(...), admin_id: int = Body(...), db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    db_event = crud.update_event(db, event_id, event)
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    return db_event

@app.delete("/events/{event_id}")
def delete_event(event_id: int, admin_id: int, db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    event = crud.delete_event(db, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"success": True}

# --- LECTURES ---
@app.get("/lectures", response_model=list[schemas.LectureOut])
def get_lectures(db: Session = Depends(get_db)):
    return crud.get_lectures(db)

@app.get("/lectures/{lecture_id}", response_model=schemas.LectureOut)
def get_lecture(lecture_id: int, db: Session = Depends(get_db)):
    lecture = crud.get_lecture(db, lecture_id)
    if not lecture:
        raise HTTPException(status_code=404, detail="Lecture not found")
    return lecture

@app.post("/lectures", response_model=schemas.LectureOut)
def add_lecture(lecture: schemas.LectureCreate = Body(...), admin_id: int = Body(...), db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    new_lecture = crud.create_lecture(db, lecture, admin_id=admin.id)
    users = db.query(models.User).all()
    for user in users:
        send_email(user.email, "New Lecture", "A new lecture was added to Faidah Youth Movement. Just do quick and read!")
    return new_lecture

@app.put("/lectures/{lecture_id}", response_model=schemas.LectureOut)
def edit_lecture(lecture_id: int, lecture: schemas.LectureCreate = Body(...), admin_id: int = Body(...), db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    db_lecture = crud.update_lecture(db, lecture_id, lecture)
    if not db_lecture:
        raise HTTPException(status_code=404, detail="Lecture not found")
    return db_lecture

@app.delete("/lectures/{lecture_id}")
def delete_lecture(lecture_id: int, admin_id: int, db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    lecture = crud.delete_lecture(db, lecture_id)
    if not lecture:
        raise HTTPException(status_code=404, detail="Lecture not found")
    return {"success": True}

# --- ANNOUNCEMENTS ---
@app.get("/announcements", response_model=list[schemas.AnnouncementOut])
def get_announcements(db: Session = Depends(get_db)):
    return crud.get_announcements(db)

@app.get("/announcements/{announcement_id}", response_model=schemas.AnnouncementOut)
def get_announcement(announcement_id: int, db: Session = Depends(get_db)):
    announcement = crud.get_announcement(db, announcement_id)
    if not announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return announcement

@app.post("/announcements", response_model=schemas.AnnouncementOut)
def add_announcement(
    admin_id: int = Form(...),
    title: str = Form(...),
    message: str = Form(...),
    file: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    photo_path = None
    if file:
        ext = os.path.splitext(file.filename)[1]
        filename = f"announcement_{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}{ext}"
        photo_path = os.path.join("uploads", filename)
        os.makedirs("uploads", exist_ok=True)
        with open(photo_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    announcement = schemas.AnnouncementCreate(title=title, message=message)
    new_announcement = crud.create_announcement(db, announcement, admin_id=admin.id, photo_path=photo_path)
    users = db.query(models.User).all()
    for user in users:
        send_email(user.email, "New Announcement", "A new announcement was added to Faidah Youth Movement. Just do quick and read!")
    return new_announcement

@app.put("/announcements/{announcement_id}", response_model=schemas.AnnouncementOut)
def edit_announcement(announcement_id: int, announcement: schemas.AnnouncementCreate = Body(...), admin_id: int = Body(...), db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    db_announcement = crud.update_announcement(db, announcement_id, announcement)
    if not db_announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return db_announcement

@app.delete("/announcements/{announcement_id}")
def delete_announcement(announcement_id: int, admin_id: int, db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    announcement = crud.delete_announcement(db, announcement_id)
    if not announcement:
        raise HTTPException(status_code=404, detail="Announcement not found")
    return {"success": True}

# --- NOTIFICATIONS ---
@app.get("/notifications", response_model=list[schemas.NotificationOut])
def get_notifications(db: Session = Depends(get_db)):
    return db.query(models.Notification).all()

# --- LIVE VIDEOS ---
@app.get("/live-videos", response_model=list[schemas.LiveVideoOut])
def get_live_videos(db: Session = Depends(get_db)):
    return crud.get_live_videos(db)

@app.get("/live-videos/{live_video_id}", response_model=schemas.LiveVideoOut)
def get_live_video(live_video_id: int, db: Session = Depends(get_db)):
    lv = crud.get_live_video(db, live_video_id)
    if not lv:
        raise HTTPException(status_code=404, detail="Live video not found")
    return lv

@app.post("/live-videos", response_model=schemas.LiveVideoOut)
def add_live_video(live_video: schemas.LiveVideoCreate, admin_id: int = Body(...), db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    new_lv = crud.create_live_video(db, live_video)
    users = db.query(models.User).all()
    for user in users:
        send_email(user.email, "New Live Video", "A new live video was added to Faidah Youth Movement. Just do quick and watch!")
    return new_lv

@app.put("/live-videos/{live_video_id}", response_model=schemas.LiveVideoOut)
def edit_live_video(live_video_id: int, live_video: schemas.LiveVideoCreate = Body(...), admin_id: int = Body(...), db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    db_lv = crud.update_live_video(db, live_video_id, live_video)
    if not db_lv:
        raise HTTPException(status_code=404, detail="Live video not found")
    return db_lv

@app.delete("/live-videos/{live_video_id}")
def delete_live_video(live_video_id: int, admin_id: int, db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    lv = crud.delete_live_video(db, live_video_id)
    if not lv:
        raise HTTPException(status_code=404, detail="Live video not found")
    return {"success": True}

# --- ADMIN SEND CUSTOM EMAIL ---
@app.post("/admin/send-email")
def admin_send_email(admin_id: int = Form(...), to_email: str = Form(...), subject: str = Form(...), body: str = Form(...), db: Session = Depends(get_db)):
    admin = crud.get_user_by_id(db, admin_id)
    if not admin or not admin.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    send_email(to_email, subject, body)
    return {"success": True}

# --- DIRECT MESSAGES ---
@app.get("/messages/{user_id}", response_model=list[schemas.DirectMessageOut])
def get_messages(user_id: int, db: Session = Depends(get_db)):
    return crud.get_messages_for_user(db, user_id)

@app.post("/messages", response_model=schemas.DirectMessageOut)
def send_message(msg: schemas.DirectMessageCreate, db: Session = Depends(get_db)):
    return crud.create_direct_message(db, msg)

@app.get("/")
def root():
    return {"message": "Faidah Youth Movement API"}