# Repository pattern is a design pattern that is
# used to separate the data access logic (from DB) from the business logic.

from sqlalchemy.orm import Session

from app.modules.auth.models import User, UserRole


class UserRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)  # User.objects.get(id=user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.db.query(User).filter(User.email == email).first()

    def list_users(self, skip: int = 0, limit: int = 10) -> list[User]:
        return self.db.query(User).offset(skip).limit(limit).all()

    def create_user(self, user: User) -> User:
        # It registers in the SQLAlchemy session (cache) in local memory 
        # so that a DB commit can happen. DB Change = false
        self.db.add(user) 

        # It commits the changes to the DB. DB Change = true
        self.db.commit()

        # It refreshes the user object with the latest data from the DB.
        self.db.refresh(user)
        return user

    def update_role(self, user: User, role: UserRole) -> User:
        user.role = role
        self.db.commit()
        self.db.refresh(user)
        return user
