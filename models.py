from sqlalchemy import Column, Integer, String, Boolean, Text, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)
    phone = Column(String)
    address = Column(String, nullable=True)
    location_lat = Column(Float, nullable=True)
    location_lng = Column(Float, nullable=True)
    is_admin = Column(Boolean, default=False)
    avatar_path = Column(String, nullable=True)
    email = Column(String, unique=True, index=True)
    name = Column(String)
    last_active = Column(DateTime, default=datetime.datetime.utcnow)

    events = relationship("Event", back_populates="creator", cascade="all, delete-orphan")
    lectures = relationship("Lecture", back_populates="creator", cascade="all, delete-orphan")
    announcements = relationship("Announcement", back_populates="creator", cascade="all, delete-orphan")

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(Text)
    date_gregorian = Column(String)
    date_hijri = Column(String)
    time = Column(String)
    photo_path = Column(String)
    created_by = Column(Integer, ForeignKey("users.id"))
    creator = relationship("User", back_populates="events")

class Lecture(Base):
    __tablename__ = "lectures"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(Text)
    photo_path = Column(String)
    docx_path = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    created_by = Column(Integer, ForeignKey("users.id"))
    creator = relationship("User", back_populates="lectures")

class Announcement(Base):
    __tablename__ = "announcements"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    message = Column(Text)
    photo_path = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    created_by = Column(Integer, ForeignKey("users.id"))
    creator = relationship("User", back_populates="announcements")

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    message = Column(Text)
    photo_path = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    pinned = Column(Boolean, default=False)

class LiveVideo(Base):
    __tablename__ = "live_videos"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    video_path = Column(String)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class DirectMessage(Base):
    __tablename__ = "direct_messages"
    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("users.id"))
    receiver_id = Column(Integer, ForeignKey("users.id"))
    content = Column(Text)
    sent_at = Column(DateTime, default=datetime.datetime.utcnow)