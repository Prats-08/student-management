
"""updated constraints

Revision ID: 4a0123050da6
Revises: c300d882a817
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '4a0123050da6'
down_revision: Union[str, Sequence[str], None] = 'c300d882a817'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


NAMING_CONVENTION = {
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
}


def upgrade() -> None:

    # 1. Add nullable user_id to Student.
    # SQLite supports ADD COLUMN directly.
    op.add_column(
        "Student",
        sa.Column("user_id", sa.Integer(), nullable=True)
    )

    # 2. Transfer existing relationships.
    connection = op.get_bind()

    connection.execute(sa.text("""
        UPDATE Student
        SET user_id = (
            SELECT User.id
            FROM User
            WHERE User.user_id = Student.id
        )
    """))

    # 3. Validate that every student has a corresponding user.
    missing = connection.execute(sa.text("""
        SELECT COUNT(*)
        FROM Student
        WHERE user_id IS NULL
    """)).scalar_one()

    if missing:
        raise RuntimeError(
            f"{missing} student(s) have no associated user. "
            "Cannot enforce NOT NULL."
        )

    # 4. Check for duplicate user associations.
    duplicates = connection.execute(sa.text("""
        SELECT user_id
        FROM Student
        GROUP BY user_id
        HAVING COUNT(*) > 1
    """)).fetchall()

    if duplicates:
        raise RuntimeError(
            "Duplicate user associations found. "
            "Cannot enforce one-to-one relationship."
        )

    # 5. Remove the old foreign key and column from User.
    # Batch mode recreates the table in SQLite.
    with op.batch_alter_table(
        "User",
        naming_convention=NAMING_CONVENTION
    ) as batch_op:

        batch_op.drop_constraint(
            "fk_User_user_id_Student",
            type_="foreignkey"
        )

        batch_op.drop_column("user_id")

    # 6. Make Student.user_id NOT NULL and add constraints.
    with op.batch_alter_table(
        "Student",
        naming_convention=NAMING_CONVENTION
    ) as batch_op:

        batch_op.alter_column(
            "user_id",
            existing_type=sa.Integer(),
            nullable=False
        )

        batch_op.create_unique_constraint(
            "uq_Student_user_id",
            ["user_id"]
        )

        batch_op.create_foreign_key(
            "fk_Student_user_id_User",
            "User",
            ["user_id"],
            ["id"]
        )


def downgrade() -> None:

    # 1. Restore the old User.user_id column.
    op.add_column(
        "User",
        sa.Column("user_id", sa.Integer(), nullable=True)
    )

    connection = op.get_bind()

    # 2. Restore the old relationships.
    connection.execute(sa.text("""
        UPDATE User
        SET user_id = (
            SELECT Student.id
            FROM Student
            WHERE Student.user_id = User.id
        )
    """))

    # 3. Remove the new constraints and column.
    with op.batch_alter_table(
        "Student",
        naming_convention=NAMING_CONVENTION
    ) as batch_op:

        batch_op.drop_constraint(
            "fk_Student_user_id_User",
            type_="foreignkey"
        )

        batch_op.drop_constraint(
            "uq_Student_user_id",
            type_="unique"
        )

        batch_op.drop_column("user_id")

    # 4. Restore the old foreign key.
    with op.batch_alter_table(
        "User",
        naming_convention=NAMING_CONVENTION
    ) as batch_op:

        batch_op.create_foreign_key(
            "fk_User_user_id_Student",
            "Student",
            ["user_id"],
            ["id"]
        )
