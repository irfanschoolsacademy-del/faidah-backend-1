from sqlalchemy.orm import Session
import models, schemas
from auth import get_password_hash, verify_password
from datetime import datetime, timedelta

# --- USER CRUD ---
def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate, username: str):
    hashed_pw = get_password_hash(user.password)
    db_user = models.User(
        username=username,
        password=hashed_pw,
        email=user.email,
        name=user.name,
        phone=user.phone,
        address=user.address,
        location_lat=user.location_lat,
        location_lng=user.location_lng
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user or not verify_password(password, user.password):
        return None
    user.last_active = datetime.utcnow()
    db.commit()
    return user

def update_last_active(db: Session, user_id: int):
    user = get_user_by_id(db, user_id)
    if user:
        user.last_active = datetime.utcnow()
        db.commit()
        db.refresh(user)
    return user

def get_online_users(db: Session, minutes=10):
    threshold = datetime.utcnow() - timedelta(minutes=minutes)
    return db.query(models.User).filter(models.User.last_active >= threshold).all()

# --- EVENTS CRUD ---
def get_events(db: Session):
    return db.query(models.Event).all()

def get_event(db: Session, event_id: int):
    return db.query(models.Event).filter(models.Event.id == event_id).first()

def create_event(db: Session, event: schemas.EventCreate, admin_id: int, photo_path: str = None):
    db_event = models.Event(**event.dict(), photo_path=photo_path, created_by=admin_id)
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def update_event(db: Session, event_id: int, event: schemas.EventCreate, photo_path: str = None):
    db_event = get_event(db, event_id)
    if not db_event:
        return None
    for key, value in event.dict().items():
        setattr(db_event, key, value)
    if photo_path:
        db_event.photo_path = photo_path
    db.commit()
    db.refresh(db_event)
    return db_event

def delete_event(db: Session, event_id: int):
    db_event = get_event(db, event_id)
    if db_event:
        db.delete(db_event)
        db.commit()
    return db_event

# --- LECTURES CRUD ---
def get_lectures(db: Session):
    return db.query(models.Lecture).all()

def get_lecture(db: Session, lecture_id: int):
    return db.query(models.Lecture).filter(models.Lecture.id == lecture_id).first()

def create_lecture(db: Session, lecture: schemas.LectureCreate, admin_id: int, photo_path: str = None, docx_path: str = None):
    db_lecture = models.Lecture(**lecture.dict(), photo_path=photo_path, docx_path=docx_path, created_by=admin_id)
    db.add(db_lecture)
    db.commit()
    db.refresh(db_lecture)
    return db_lecture

def update_lecture(db: Session, lecture_id: int, lecture: schemas.LectureCreate, photo_path: str = None, docx_path: str = None):
    db_lecture = get_lecture(db, lecture_id)
    if not db_lecture:
        return None
    for key, value in lecture.dict().items():
        setattr(db_lecture, key, value)
    if photo_path:
        db_lecture.photo_path = photo_path
    if docx_path:
        db_lecture.docx_path = docx_path
    db.commit()
    db.refresh(db_lecture)
    return db_lecture

def delete_lecture(db: Session, lecture_id: int):
    db_lecture = get_lecture(db, lecture_id)
    if db_lecture:
        db.delete(db_lecture)
        db.commit()
    return db_lecture

# --- ANNOUNCEMENTS CRUD ---
def get_announcements(db: Session):
    return db.query(models.Announcement).all()

def get_announcement(db: Session, announcement_id: int):
    return db.query(models.Announcement).filter(models.Announcement.id == announcement_id).first()

def create_announcement(db: Session, announcement: schemas.AnnouncementCreate, admin_id: int, photo_path: str = None):
    db_announcement = models.Announcement(**announcement.dict(), photo_path=photo_path, created_by=admin_id)
    db.add(db_announcement)
    db.commit()
    db.refresh(db_announcement)
    return db_announcement

def update_announcement(db: Session, announcement_id: int, announcement: schemas.AnnouncementCreate, photo_path: str = None):
    db_announcement = get_announcement(db, announcement_id)
    if not db_announcement:
        return None
    for key, value in announcement.dict().items():
        setattr(db_announcement, key, value)
    if photo_path:
        db_announcement.photo_path = photo_path
    db.commit()
    db.refresh(db_announcement)
    return db_announcement

def delete_announcement(db: Session, announcement_id: int):
    db_announcement = get_announcement(db, announcement_id)
    if db_announcement:
        db.delete(db_announcement)
        db.commit()
    return db_announcement

# --- LIVE VIDEO CRUD ---
def get_live_videos(db: Session):
    return db.query(models.LiveVideo).all()

def get_live_video(db: Session, live_video_id: int):
    return db.query(models.LiveVideo).filter(models.LiveVideo.id == live_video_id).first()

def create_live_video(db: Session, live_video: schemas.LiveVideoCreate):
    db_lv = models.LiveVideo(**live_video.dict())
    db.add(db_lv)
    db.commit()
    db.refresh(db_lv)
    return db_lv

def update_live_video(db: Session, live_video_id: int, live_video: schemas.LiveVideoCreate):
    db_lv = get_live_video(db, live_video_id)
    if not db_lv:
        return None
    for key, value in live_video.dict().items():
        setattr(db_lv, key, value)
    db.commit()
    db.refresh(db_lv)
    return db_lv

def delete_live_video(db: Session, live_video_id: int):
    db_lv = get_live_video(db, live_video_id)
    if db_lv:
        db.delete(db_lv)
        db.commit()
    return db_lv

# --- DIRECT MESSAGE CRUD ---
def get_messages_for_user(db: Session, user_id: int):
    return db.query(models.DirectMessage).filter(
        (models.DirectMessage.sender_id == user_id) |
        (models.DirectMessage.receiver_id == user_id)
    ).all()

def create_direct_message(db: Session, message: schemas.DirectMessageCreate):
    db_message = models.DirectMessage(**message.dict())
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message