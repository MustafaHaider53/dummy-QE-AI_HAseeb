from typing import Annotated, Union, TypeVar, Any
from sqlmodel.sql.expression import Select, SelectOfScalar

from app.exception import CustomException
from fastapi import Request, Depends, Header
from app.db import get_readonly_session
from app.models.readonly import User, Tenant
from app.settings import get_settings
from sqlmodel.sql.base import Executable
from sqlmodel import SQLModel
from app.logger import logger
import jwt
from jwt.exceptions import PyJWTError
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select

Settings = get_settings()
_TSelectParam = TypeVar("_TSelectParam", bound=Any)


async def authenticate(request: Request, Authorization : Annotated[str,Header()], session : AsyncSession = Depends(get_readonly_session)) -> CustomException | None:
    Authorization = Authorization.split()[-1]
    data = Auth.decode_token(Authorization.split()[-1])
    user = await Auth.get_row(session=session, statement=select(User).where(User.id == data['user_id'], ))
    tenant = await Auth.get_row(session=session, statement = select(Tenant).where(Tenant.id == data["tenant_id"] ))
    # subscription = await Auth.get_row(session=session, statement = select(Subscription).where(user.id == data["user_id"] ))
    # role = await Auth.get_role(id=data["tenant_id"], session=session)

    if not user:
        raise CustomException(message="User doesn't exist or is inactive", code=403)
    request.state.user = user
    request.state.tenant = tenant

class Auth:
    @classmethod
    def decode_token(cls, token: str):
        try:
            payload = jwt.decode(token, Settings.SECRET_KEY, algorithms=[Settings.ALGORITHM])
            return payload
        except PyJWTError as exc:
            raise CustomException(message="Token is either invalid or expired", code = 403)

    @classmethod
    async def get_row(cls, session: AsyncSession ,statement: Union[
            Select[_TSelectParam],
            SelectOfScalar[_TSelectParam],
            Executable[_TSelectParam],
        ]) -> SQLModel | None:
        try:
            result =  await session.exec(statement)
            return result.first()
        except Exception as exc:
            logger.error(str(exc))