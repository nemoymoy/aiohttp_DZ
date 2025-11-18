import asyncio
import aiohttp

async def main():

    async with aiohttp.ClientSession() as session:
        # response = await session.post(
        #     'http://localhost:8080/users/',
        #     json={"username": "user_2", "password": "password_2", "email": "email_2"},
        # )
        # print(response.status)
        # print(await response.json())

        # response = await session.get(
        #     'http://localhost:8080/users/2',
        # )
        # print(response.status)
        # print(await response.json())

        # response = await session.patch(
        #     'http://localhost:8080/users/2',
        #     json={"username": "new_name"}
        # )
        # print(response.status)
        # print(await response.json())

        response = await session.delete(
            "http://localhost:8080/users/3",
        )
        print(response.status)
        print(await response.json())

        # response = await session.post(
        #     'http://localhost:8080/ads/',
        #     json={"header": "new_6", "description": "new history 6", "user_id": 3},
        # )
        # print(response.status)
        # print(await response.json())

        # response = await session.get(
        #     'http://localhost:8080/ads/5',
        # )
        # print(response.status)
        # print(await response.json())

        # response = await session.patch(
        #     'http://localhost:8080/ads/2',
        #     json={"description": "old history 111"}
        # )
        # print(response.status)
        # print(await response.json())

        # response = await session.delete(
        #     "http://localhost:8080/ads/2",
        # )
        # print(response.status)
        # print(await response.json())

asyncio.run(main())
