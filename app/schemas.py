from typing import Literal
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=2, max_length=4000)
    conversation_id: str | None = Field(default=None, max_length=100)


class ToolExecution(BaseModel):
    name: str
    arguments: dict
    result: dict
    status: Literal["success", "error"] = "success"


class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    tools_used: list[ToolExecution] = Field(default_factory=list)
    provider: str
    model: str
    context_messages: int = 0
    attachment_processed: bool = False


class FlightStatusInput(BaseModel):
    flight_number: str = Field(min_length=2, max_length=10)
    travel_date: str = Field(description="Date in YYYY-MM-DD format")


class BookingLookupInput(BaseModel):
    booking_reference: str = Field(min_length=5, max_length=8)
    passenger_last_name: str = Field(min_length=2, max_length=60)


class BaggagePolicyInput(BaseModel):
    cabin: Literal["economy", "premium_economy", "business", "first"] = "economy"
    route_type: Literal["domestic", "international"] = "domestic"


class FlightSearchInput(BaseModel):
    origin: str = Field(min_length=3, max_length=3, description="Three-letter airport code")
    destination: str = Field(min_length=3, max_length=3, description="Three-letter airport code")
    travel_date: str = Field(description="Date in YYYY-MM-DD format")
