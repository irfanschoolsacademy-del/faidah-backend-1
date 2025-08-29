from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str
    phone: Optional[str] = None
    address: Optional[str] = None
    location_lat: Optional[float] = None
    location_lng: Optional[float] = None

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    username: str
    is_admin: bool
    avatar_path: Optional[str] = None
    last_active: Optional[datetime] = None
    class Config:
        orm_mode = True

# Event Schemas
class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    date_gregorian: Optional[str] = None
    date_hijri: Optional[str] = None
    time: Optional[str] = None

class EventCreate(EventBase):
    pass

class EventOut(EventBase):
    id: int
    photo_path: Optional[str]
    created_by: int
    class Config:
        orm_mode = True

# Lecture Schemas
class LectureBase(BaseModel):
    title: str
    description: Optional[str] = None

class LectureCreate(LectureBase):
    pass

class LectureOut(LectureBase):
    id: int
    photo_path: Optional[str]
    docx_path: Optional[str]
    created_at: datetime
    created_by: int
    class Config:
        orm_mode = True

# Announcement Schemas
class AnnouncementBase(BaseModel):
    title: str
    message: str

class AnnouncementCreate(AnnouncementBase):
    pass

class AnnouncementOut(AnnouncementBase):
    id: int
    photo_path: Optional[str]
    created_at: datetime
    created_by: int
    class Config:
        orm_mode = True

# Notification Schemas
class NotificationBase(BaseModel):
    message: str
    photo_path: Optional[str] = None
    pinned: Optional[bool] = False

class NotificationOut(NotificationBase):
    id: int
    created_at: datetime
    class Config:
        orm_mode = True

# Live Video Schemas
class LiveVideoBase(BaseModel):
    title: str
    video_path: str

class LiveVideoCreate(LiveVideoBase):
    pass

class LiveVideoOut(LiveVideoBase):
    id: int
    created_at: datetime
    class Config:
        orm_mode = True

# Direct Message Schemas
class DirectMessageBase(BaseModel):
    sender_id: int
    receiver_id: int
    content: str

class DirectMessageCreate(DirectMessageBase):
    pass

class DirectMessageOut(DirectMessageBase):
    id: int
    sent_at: datetime
    class Config:
        orm_mode = True