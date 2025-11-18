from flask import Flask, jsonify, request
from flask.views import MethodView
# from errors import HttpError
from sqlalchemy.exc import IntegrityError
# from users import UserView
# from ads import AdView
from flask_bcrypt import Bcrypt
from models import Session, User, Ad, init_orm, close_orm
# from validate_scheme import validate, CreateUser, PatchUser, CreateAd, PatchAd

import json
from aiohttp import web
from sqlalchemy.ext.asyncio import AsyncSession
from auth import hash_password

def get_error(msg: str | list | dict, cls):
    msg = {"error": msg}
    msg_json = json.dumps(msg)
    return cls(
        text=msg_json,
        content_type="application/json",
    )

async def orm_context(app: web.Application):
    print("START")
    await init_orm()
    yield
    await close_orm()
    print("FINISH")

@web.middleware
async def session_middleware(request: web.Request, handler):
    # перед каждой вью
    async with Session() as session:
        request.session = session
        response = await handler(request)
        # после каждой вью
        return response

app = web.Application()
app.cleanup_ctx.append(orm_context)
app.middlewares.append(session_middleware)

async def add_user(session: AsyncSession, user: User):
    session.add(user)
    try:
        await session.commit()
    except IntegrityError:
        raise get_error("User already exists", web.HTTPConflict)

class UserView(web.View):

    @property
    def user_id(self) -> int:
        return int(self.request.match_info["user_id"])

    @property
    def session(self) -> AsyncSession:
        return self.request.session

    async def get_user(self) -> User:
        user = await self.session.get(User, self.user_id)
        if user is None:
            raise get_error("User not found", web.HTTPNotFound)
        return user

    async def get(self):
        user = await self.get_user()
        return web.json_response(user.ad_users_json)

    # def get(self, user_id: int):
    #     user = get_user(user_id)
    #     return jsonify(user.json)

    async def post(self):
        user_json = await self.request.json()
        user = User(
            username=user_json["username"],
            password=hash_password(user_json["password"]),
            email = user_json['email']
        )
        await add_user(self.session, user)
        return web.json_response(user.id_dict)

    # def post(self):
    #     json_data = validate(CreateUser, request.json)
    #     user = User(
    #         username=json_data['username'],
    #         password=hash_password(json_data['password']),
    #         email=json_data['email'])
    #     add_user(user)
    #     return jsonify(user.id_json)

    async def patch(self):
        user = await self.get_user()
        json_data = await self.request.json()
        if "username" in json_data:
            user.username = json_data["username"]
        if "password" in json_data:
            user.password = hash_password(json_data["password"])
        if "email" in json_data:
            user.email = json_data["email"]
        await add_user(self.session, user)
        return web.json_response(user.id_dict)

    # def patch(self, user_id: int):          # РЕДАКТИРОВАТЬ
    #     json_data = validate(PatchUser, request.json)
    #     user = get_user(user_id)
    #     if 'username' in json_data:
    #         user.username = json_data['username']
    #     if 'password' in json_data:
    #         user.password = hash_password(json_data['password'])
    #     add_user(user)
    #     return jsonify(user.id_json)

    async def delete(self):
        user = await self.get_user()
        await self.session.delete(user)
        await self.session.commit()
        return web.json_response({"status": "deleted"})

    # def delete(self, user_id: int):
    #     user = get_user(user_id)
    #     request.session.delete(user)
    #     request.session.commit()
    #     return jsonify({'status': 'user delete success'})

async def add_ad(session: AsyncSession, ad: Ad):
    session.add(ad)
    try:
        await session.commit()
    except IntegrityError:
        raise get_error("Advertisement already exists OR User (user_id) not found", web.HTTPConflict)

class AdView(web.View):

    @property
    def ad_id(self) -> int:
        return int(self.request.match_info["ad_id"])

    @property
    def session(self) -> AsyncSession:
        return self.request.session

    async def get_ad(self) -> Ad:
        ad = await self.session.get(Ad, self.ad_id)
        if ad is None:
            raise get_error("Advertisement not found", web.HTTPNotFound)
        return ad

    async def get(self):
        ad = await self.get_ad()
        return web.json_response(ad.ads_json)

    # def get(self, ad_id: int):
    #     ad = get_ad(ad_id)
    #     return jsonify(ad.json)

    async def post(self):
        ad_json = await self.request.json()
        ad = Ad(
            header=ad_json["header"],
            description=ad_json["description"],
            user_id=ad_json['user_id']
        )
        await add_ad(self.session, ad)
        return web.json_response(ad.id_dict)

    # def post(self):
    #     json_data = validate(CreateAd, request.json)
    #     ad = Ad(header=json_data['header'], description=json_data['description'], user_id=json_data['user_id'])
    #     add_ad(ad)
    #     return jsonify(ad.id_json)

    async def patch(self):
        ad = await self.get_ad()
        json_data = await self.request.json()
        if "header" in json_data:
            ad.header = json_data["header"]
        if "description" in json_data:
            ad.description = hash_password(json_data["description"])
        if "user_id" in json_data:
            ad.user_id = json_data["user_id"]
        await add_ad(self.session, ad)
        return web.json_response(ad.id_dict)

    # def patch(self, ad_id: int):
    #     json_data = validate(PatchAd, request.json)
    #     ad = get_ad(ad_id)
    #     if 'header' in json_data:
    #         ad.header = json_data['header']
    #     if 'description' in json_data:
    #         ad.description = json_data['description']
    #     add_ad(ad)
    #     return jsonify(ad.id_json)

    async def delete(self):
        ad = await self.get_ad()
        await self.session.delete(ad)
        await self.session.commit()
        return web.json_response({"status": "advertisement delete success"})

    # def delete(self, ad_id: int):
    #     ad = get_ad(ad_id)
    #     request.session.delete(ad)
    #     request.session.commit()
    #     return jsonify({'status': 'advertisement delete success'})


async def hello_world(request: web.Request):
    some_id = int(request.match_info["some_id"])
    qs = request.query
    qs.get("key")
    json_data = await request.json()
    print(f"{some_id=}")
    print(f"{qs=}")
    print(f"{json_data=}")
    print(f"{request.headers=}")
    return web.json_response({"hello": "world"})

app.add_routes(
    [
        web.get(r"/users/{user_id:\d+}", UserView),
        web.patch(r"/users/{user_id:\d+}", UserView),
        web.delete(r"/users/{user_id:\d+}", UserView),
        web.post(r"/users/", UserView),
        web.get(r"/ads/{ad_id:\d+}", AdView),
        web.patch(r"/ads/{ad_id:\d+}", AdView),
        web.delete(r"/ads/{ad_id:\d+}", AdView),
        web.post(r"/ads/", AdView),
        web.post(r"/hello/world/{some_id:\d+}", hello_world),
    ]
)

web.run_app(app)

