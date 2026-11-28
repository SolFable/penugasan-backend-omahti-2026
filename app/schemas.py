from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictInput(BaseModel):
    # Salah ketik nama kolom atau usaha mengirim user_id akan ditolak.
    model_config = ConfigDict(extra="forbid")


class RegisterInput(StrictInput):
    username: str = Field(min_length=3, max_length=30, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def lowercase_username(cls, value):
        return value.lower()


class LoginInput(StrictInput):
    username: str = Field(min_length=1, max_length=30)
    password: str = Field(min_length=1, max_length=128)


class UserOutput(BaseModel):
    id: int
    username: str
    created_at: datetime


class TokenOutput(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class TaskInput(StrictInput):
    title: str = Field(min_length=1, max_length=150)
    description: str = Field(default="", max_length=1000)

    @field_validator("title", mode="before")
    @classmethod
    def trim_title(cls, value):
        return value.strip() if isinstance(value, str) else value


class TaskUpdate(StrictInput):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    completed: bool | None = Field(default=None, strict=True)

    @field_validator("title", mode="before")
    @classmethod
    def trim_title(cls, value):
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode="after")
    def check_changes(self):
        if not self.model_fields_set:
            raise ValueError("Kirim minimal satu kolom untuk diubah.")
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"Kolom {field} tidak boleh null.")
        return self


class TaskOutput(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    created_at: datetime
    updated_at: datetime
