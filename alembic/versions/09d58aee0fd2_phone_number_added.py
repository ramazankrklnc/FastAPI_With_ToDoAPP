"""Phone Number Added

Revision ID: 09d58aee0fd2
Revises: 
Create Date: 2026-03-24 15:51:12.595489

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '09d58aee0fd2'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users', sa.Column('phone_number', sa.String, nullable=True))


# nullable = True demek o sütun boşsa bile sorun değil demek.

def downgrade() -> None:
    # op.drop_column('users', 'phone_number')   # Bu da silme kodu
    pass