import os
import asyncio
import json
from aiohttp import web
from sqlalchemy import select, text
from models import AsyncSession, Ad, engine

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

routes = web.RouteTableDef()


def ad_to_dict(ad):
    return {
        "id": ad.id,
        "title": ad.title,
        "description": ad.description,
        "owner": ad.owner,
        "created_at": ad.created_at.isoformat() if ad.created_at else None
    }


@routes.post("/ads")
async def create_ad(request):
    data = await request.json()
    title = data.get("title")
    owner = data.get("owner")
    description = data.get("description")

    if not title or not owner:
        return web.json_response({"error": "title and owner are required"}, status=400)

    async with AsyncSession() as session:
        ad = Ad(title=title, owner=owner, description=description)
        session.add(ad)
        await session.commit()
        await session.refresh(ad)
        return web.json_response(ad_to_dict(ad), status=201)


@routes.get(r"/ads/{ad_id:\d+}")
async def get_ad(request):
    ad_id = int(request.match_info["ad_id"])
    async with AsyncSession() as session:
        ad = await session.get(Ad, ad_id)
        if not ad:
            raise web.HTTPNotFound(
                text=json.dumps({"error": "ad not found"}),
                content_type="application/json"
            )
        return web.json_response(ad_to_dict(ad))


@routes.get("/ads")
async def list_ads(request):
    limit = int(request.query.get("limit", 50))
    offset = int(request.query.get("offset", 0))
    async with AsyncSession() as session:
        result = await session.execute(select(Ad).limit(limit).offset(offset))
        ads = result.scalars().all()
        return web.json_response([ad_to_dict(a) for a in ads])


@routes.put(r"/ads/{ad_id:\d+}")
async def update_ad(request):
    ad_id = int(request.match_info["ad_id"])
    data = await request.json()
    async with AsyncSession() as session:
        ad = await session.get(Ad, ad_id)
        if not ad:
            raise web.HTTPNotFound(
                text=json.dumps({"error": "ad not found"}),
                content_type="application/json"
            )

        title = data.get("title")
        description = data.get("description")
        owner = data.get("owner")

        if title is not None:
            ad.title = title
        if description is not None:
            ad.description = description
        if owner is not None:
            ad.owner = owner

        session.add(ad)
        await session.commit()
        await session.refresh(ad)
        return web.json_response(ad_to_dict(ad))


@routes.delete(r"/ads/{ad_id:\d+}")
async def delete_ad(request):
    ad_id = int(request.match_info["ad_id"])
    async with AsyncSession() as session:
        ad = await session.get(Ad, ad_id)
        if not ad:
            raise web.HTTPNotFound(
                text=json.dumps({"error": "ad not found"}),
                content_type="application/json"
            )
        await session.delete(ad)
        await session.commit()
        return web.json_response({"status": "deleted"})


async def on_startup(app):
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        print("DB connected")
    except Exception as e:
        print("DB connection failed:", e)


def create_app():
    app = web.Application()
    app.add_routes(routes)
    app.on_startup.append(on_startup)
    return app


if __name__ == "__main__":
    web.run_app(create_app(), host="0.0.0.0", port=8080)
