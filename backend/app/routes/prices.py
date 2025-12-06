from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from datetime import datetime, timedelta
from typing import Optional
import asyncio
import json

from app.schemas.price import PriceData, PriceHistory, PriceCandle
from app.services.prices import price_service

router = APIRouter()


@router.get("/current", response_model=PriceData)
async def get_current_price():
    """Get the current XRP/USD price from GMX."""
    return await price_service.get_current_price()


@router.get("/history", response_model=PriceHistory)
async def get_price_history(
    hours: int = Query(default=24, ge=1, le=168),
    interval_minutes: int = Query(default=5, ge=1, le=60),
):
    """Get historical price data for the specified time period."""
    return await price_service.get_price_history(hours=hours, interval_minutes=interval_minutes)


@router.get("/candles", response_model=list[PriceCandle])
async def get_candles(
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None,
    limit: int = Query(default=100, ge=1, le=1000),
):
    """Get price candles within the specified time range."""
    if end_time is None:
        end_time = datetime.utcnow()
    if start_time is None:
        start_time = end_time - timedelta(hours=24)
    
    return await price_service.get_candles(start_time=start_time, end_time=end_time, limit=limit)


@router.get("/stream")
async def stream_prices():
    """Server-Sent Events stream for live price updates."""
    async def event_generator():
        last_price = None
        while True:
            try:
                price_data = await price_service.get_current_price()
                if price_data and (last_price is None or price_data.price != last_price):
                    last_price = price_data.price
                    yield f"data: {json.dumps(price_data.model_dump(mode='json'))}\n\n"
                await asyncio.sleep(1)
            except asyncio.CancelledError:
                break
            except Exception as e:
                yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"
                await asyncio.sleep(5)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )



