"""
食材相关Pydantic模型
"""
from pydantic import BaseModel, Field
from uuid import UUID

class IngredientNameResponse(BaseModel):
    iid: UUID = Field(..., description="食材ID")
    iname: str = Field(..., description="食材名称")


    class Config:
        from_attributes = True

