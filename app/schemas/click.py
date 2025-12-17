from pydantic import BaseModel


class ClickRequest(BaseModel):
    product_id: int
