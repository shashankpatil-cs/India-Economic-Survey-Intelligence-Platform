from sqlalchemy import Column, BigInteger, Text, Integer, Boolean, TIMESTAMP
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy import func


class Base(DeclarativeBase):
    pass
