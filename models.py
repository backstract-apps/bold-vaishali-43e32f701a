from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class GameDailyWords(Base):
    __tablename__ = "game_daily_words"

    id = Column(Integer, primary_key=True, autoincrement=True)
    word = Column(String)
    game_date_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GameLeaderboard(Base):
    __tablename__ = "game_leaderboard"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    leaderboard_rank = Column(Integer)
    current_streak = Column(Integer)
    total_games_won = Column(Integer)
    last_updated_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GamePlayerStats(Base):
    __tablename__ = "game_player_stats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    current_streak = Column(Integer)
    max_streak = Column(Integer)
    total_games_played = Column(Integer)
    total_games_won = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GameSessions(Base):
    __tablename__ = "game_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    daily_word_id = Column(Integer)
    guesses = Column(String, nullable=True)
    status = Column(String)
    attempts_used = Column(Integer)
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    share_token = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SocialFriendships(Base):
    __tablename__ = "social_friendships"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    friend_user_id = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserGameSettings(Base):
    __tablename__ = "user_game_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    hard_mode_enabled = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


