from collections import defaultdict
from collections.abc import Sequence
from typing import Annotated, Any

from fastapi import APIRouter, Path, Request
from pydantic import AfterValidator, BaseModel, Field
from sqlalchemy import Connection, Engine, Row, case, func, select

from app.imports_api import LARGEST_ID
from app.reviewing import Decision, PersonAnswer, answer_review
from app.rules.address import HouseKey
from app.rules.merge import Question
from app.saved_houses import to_key
from app.saved_reviews import ReviewOption
from app.tables import Property, Review
from app.typed_text import tidy_typed

router = APIRouter(prefix="/api/reviews")

REVIEWS_SHOWN = 50
FIELD_ORDER = ("list_price", "sqft", "beds", "baths")

type Typed = Annotated[str, AfterValidator(tidy_typed)]


class Building(BaseModel):
    number: int
    house_id: int
    year_built: int | None
    lot_sqft: float | None
    property_type: str | None


class ReviewHouse(BaseModel):
    id: int
    address: str


class OpenQuestion(BaseModel):
    id: int
    house: ReviewHouse
    question: Question
    field: str | None
    reason: str
    options: list[ReviewOption]
    suggested_value: str | None
    suggestion_reason: str | None
    # Filled when the address has more than one, so a person can choose.
    buildings: list[Building]


class ReviewQueue(BaseModel):
    total: int
    reviews: list[OpenQuestion]


class AnswerIn(BaseModel):
    decision: Decision
    name: Typed = Field(max_length=100)
    value: Typed | None = Field(default=None, max_length=50)
    note: Typed = Field(default="", max_length=500)
    building: int | None = None


class AnswerOut(BaseModel):
    open_questions: int


def address_line(house: Row[Any]) -> str:
    street = f"{house.street} Unit {house.unit}" if house.unit else house.street
    number = house.building_number
    building = f" (building {number})" if number > 1 else ""
    return f"{street}, {house.city}, {house.state}{building}"


@router.get("")
def list_reviews(request: Request) -> ReviewQueue:
    engine: Engine = request.app.state.engine
    price_first = case(
        *((Review.field == name, rank) for rank, name in enumerate(FIELD_ORDER)),
        else_=len(FIELD_ORDER),
    )
    with engine.connect() as connection:
        reviews = connection.execute(
            select(Review)
            .where(Review.decision.is_(None))
            .order_by(price_first, Review.id)
            .limit(REVIEWS_SHOWN)
        ).all()
        ids = {review.property_id for review in reviews}
        houses = {
            house.id: house
            for house in connection.execute(
                select(Property).where(Property.id.in_(ids))
            )
        }
        buildings = find_buildings(connection, list(houses.values()))
        total = count_open(connection)
    return ReviewQueue(
        total=total,
        reviews=[
            OpenQuestion(
                id=review.id,
                house=ReviewHouse(
                    id=review.property_id,
                    address=address_line(houses[review.property_id]),
                ),
                question=review.question,
                field=review.field,
                reason=review.reason,
                options=[ReviewOption.model_validate(o) for o in review.options],
                suggested_value=review.suggested_value,
                suggestion_reason=review.suggestion_reason,
                buildings=(
                    buildings[to_key(houses[review.property_id])]
                    if review.question == Question.SAME_HOUSE
                    else []
                ),
            )
            for review in reviews
        ],
    )


def find_buildings(
    connection: Connection, houses: Sequence[Row[Any]]
) -> dict[HouseKey, list[Building]]:
    found: dict[HouseKey, list[Building]] = defaultdict(list)
    rows = connection.execute(
        select(Property)
        .where(Property.street.in_({house.street for house in houses}))
        .order_by(Property.building_number)
    )
    for row in rows:
        found[to_key(row)].append(
            Building(
                number=row.building_number,
                house_id=row.id,
                year_built=row.year_built,
                lot_sqft=row.lot_sqft,
                property_type=row.property_type,
            )
        )
    several = {key: every for key, every in found.items() if len(every) > 1}
    return defaultdict(list, several)


def count_open(connection: Connection) -> int:
    open_ones = select(func.count()).where(Review.decision.is_(None))
    return connection.scalar(open_ones.select_from(Review)) or 0


@router.post("/{review_id}/answer")
def save_answer(
    request: Request,
    review_id: Annotated[int, Path(le=LARGEST_ID)],
    body: AnswerIn,
) -> AnswerOut:
    engine: Engine = request.app.state.engine
    answer = PersonAnswer(
        decision=body.decision,
        name=body.name,
        value=body.value or "",
        note=body.note,
        building=body.building,
    )
    answer_review(engine, review_id, answer)
    with engine.connect() as connection:
        return AnswerOut(open_questions=count_open(connection))
