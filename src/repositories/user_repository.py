from sqlmodel import Session, select

from models.user import User


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def save(self, user: User) -> User:
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def get(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        return self.session.exec(statement).first()

    def get_all(self) -> list[User]:
        return list(self.session.exec(select(User)).all())

    def delete(self, user: User) -> None:
        self.session.delete(user)
        self.session.commit()
