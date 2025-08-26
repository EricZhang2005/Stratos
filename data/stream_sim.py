import asyncio
import pandas as pd
from core.events import Bar

class SimStream:
    def __init__(self, data: dict[str, pd.DataFrame]):
        self.data = data

    async def bars(self, symbols: list[str]):
        frames = []
        for s in symbols:
            d = self.data[s].copy()
            d['symbol'] = s
            frames.append(d)
        merged = pd.concat(frames).sort_values('timestamp')
        for _, row in merged.iterrows():
            yield Bar(ts=int(row['timestamp'].value/10**6), symbol=row['symbol'],
                      open=row['open'], high=row['high'], low=row['low'],
                      close=row['close'], volume=int(row['volume']))
            await asyncio.sleep(0)