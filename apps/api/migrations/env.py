"""Alembic environment for KAVACH API."""

from logging.config import fileConfig

from alembic import context

from kavach_api.db import Base
from kavach_api.models import orm  # noqa: F401

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata
