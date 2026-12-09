from typing import Literal

from pydantic import BaseModel, Field

class Complaint(BaseModel):
    complaint_id: str = Field(pattern=r"^C\d{3}$")
    customer_id: str = Field(pattern=r"^SB\d{4}$")
    channel: Literal["app", "branch", "email", "phone"]
    text: str = Field(min_length=10)

class Traige(BaseModel):
    catergory: Literal["Card", "Loan", "Account", "Digital"]
    urgenct: Literal["low", "medium", "high"]
    reason: str = Field(len=3, output_len= 200)

