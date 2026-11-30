from pydantic import BaseModel, ConfigDict


class FAQItemBase(BaseModel):
    question: str
    answer: str
    category: str = "Umumiy"
    order: int = 0
    is_active: bool = True


class FAQItemCreate(FAQItemBase):
    pass


class FAQItemResponse(FAQItemBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
