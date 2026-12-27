import sys,os,types,ast,asyncio
from pathlib import Path as P
root=P(os.environ['PAPERMIND_BACKEND']).resolve()
sys.path.insert(0,str(root))
from app.services.memory_vault_service import create_rule,list_rules
from app.models.memory_vault import MemoryRule
from app.models.literature import *
from app.schemas.literature import LiteratureItemCreate,IdentifierInput
from app.database.mysql import Base
from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker
from sqlalchemy import text
# Load service source without eager imports of unrelated PDF, RAG, storage and network clients.
def service(name):
 p=root/'app/services'/(name+'.py')
 t=ast.parse(p.read_bytes())
 t.body=[a for a in t.body if not isinstance(a,ast.ImportFrom) or a.module not in {'app.services.paper_service','app.services.artifact_service','app.literature.metadata_providers','app.research_agent.tools.literature_search'}]
 m=types.ModuleType('app.services.'+name);sys.modules[m.__name__]=m
 exec(compile(t,str(p),'exec'),vars(m));return m
lib=service('literature_service')
acq=service('literature_acquisition_service')
async def init(e):
 async with e.begin() as conn:
  for cls in [MemoryRule,LiteratureItem,Identifier,AuditLog,CollectionItem,LiteratureCreator,LiteratureTag]:
   await conn.run_sync(lambda c:cls.__table__.create(c,checkfirst=True))
