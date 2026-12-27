import sys,asyncio
from pathlib import Path
sys.path.insert(0,str(Path('../PaperMindLab/backend').resolve()))
import app.main
from app.database.mysql import Base,engine,init_db
from sqlalchemy import String
assert engine.url.database=='study' and engine.url.port==33987
Base.metadata.tables['note_links'].c.raw_target.type=String(500)
async def setup():
 try:await init_db();print('schema ready')
 finally:await engine.dispose()
asyncio.run(setup())
