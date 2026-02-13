from pydantic import BaseModel, HttpUrl

class URLBase(BaseModel):
    target_url: HttpUrl

class URLCreate(URLBase):
    pass

class URLResponse(BaseModel):
    short_url: str
    message: str = "Your short url is ready!"
