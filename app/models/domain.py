from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, Text, Float, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id_user: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    surname_user: Mapped[str] = mapped_column(Text, nullable=False)
    name_user: Mapped[str] = mapped_column(Text, nullable=False)
    vk_user_id: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, unique=True)

    walks_first: Mapped[list["Walk"]] = relationship(
        foreign_keys="Walk.id_user_first_walk", back_populates="user_first"
    )
    walks_second: Mapped[list["Walk"]] = relationship(
        foreign_keys="Walk.id_user_second_walk", back_populates="user_second"
    )
    unknown_walks: Mapped[list["UnknownWalk"]] = relationship(back_populates="user")


class CompanyType(Base):
    __tablename__ = "companies_types"

    id_company_type: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name_company_type: Mapped[str] = mapped_column(Text, nullable=False)


class StatusWalk(Base):
    __tablename__ = "statuses_walk"

    id_status_walk: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name_status_walk: Mapped[str] = mapped_column(Text, nullable=False)


class ApplicationStatus(Base):
    __tablename__ = "application_statuses"

    id_application_status: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name_application_status: Mapped[str] = mapped_column(Text, nullable=False)


class Category(Base):
    __tablename__ = "categories"

    id_category: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name_category: Mapped[str] = mapped_column(Text, nullable=False)
    description_category: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class Spot(Base):
    __tablename__ = "spots"

    id_spot: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name_spot: Mapped[str] = mapped_column(Text, nullable=False)
    description_spot: Mapped[str] = mapped_column(Text, nullable=False)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)


class BudgetType(Base):
    __tablename__ = "budgets_types"

    id_budget_type: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name_budget_type: Mapped[str] = mapped_column(Text, nullable=False)
    description_budget_type: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class Route(Base):
    __tablename__ = "routes"

    id_route: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name_route: Mapped[str] = mapped_column(Text, nullable=False)
    description_route: Mapped[str] = mapped_column(Text, nullable=False)
    budget_type_route: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("budgets_types.id_budget_type"), nullable=True
    )
    category_category_route: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("categories.id_category"), nullable=True
    )
    status_status_walk_walk: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("statuses_walk.id_status_walk"), nullable=True
    )
    status_walk_route: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("walks.id_walk", use_alter=True, name="fk_routes_status_walk_route"),
        nullable=True,
    )

    spots_in_route: Mapped[list["SpotInRoute"]] = relationship(back_populates="route")


class Walk(Base):
    __tablename__ = "walks"

    id_walk: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    time_start_walk: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    time_end_walk: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    id_user_first_walk: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id_user"), nullable=True
    )
    id_user_second_walk: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id_user"), nullable=True
    )
    status_status_walk_walk: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("statuses_walk.id_status_walk"), nullable=True
    )
    company_type_companies_type_walk: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("companies_types.id_company_type"), nullable=True
    )
    walking_route_route_walk: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("routes.id_route", use_alter=True, name="fk_walks_route"),
        nullable=True,
    )

    user_first: Mapped[Optional["User"]] = relationship(
        foreign_keys=[id_user_first_walk], back_populates="walks_first"
    )
    user_second: Mapped[Optional["User"]] = relationship(
        foreign_keys=[id_user_second_walk], back_populates="walks_second"
    )


class SpotInRoute(Base):
    __tablename__ = "spots_in_the_routes"

    id_spot_in_the_rout: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    spots_in_the_route_spot_in_the_route: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("routes.id_route"), nullable=True
    )
    index_spot_in_the_rout_spot: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("spots.id_spot"), nullable=True
    )

    route: Mapped[Optional["Route"]] = relationship(back_populates="spots_in_route")


class UnknownWalk(Base):
    __tablename__ = "unknown_walk"

    id_unknown_walk: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_involved_unknown_walk: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id_user"), nullable=False
    )
    status_status_walk_unknown_walk: Mapped[int] = mapped_column(
        Integer, ForeignKey("statuses_walk.id_status_walk"), nullable=False
    )
    walk_walk_unknown_walk: Mapped[int] = mapped_column(Integer, ForeignKey("walks.id_walk"), nullable=False)
    application_status_unknown_walk: Mapped[int] = mapped_column(
        Integer, ForeignKey("application_statuses.id_application_status"), nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="unknown_walks")
