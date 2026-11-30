import os
from pathlib import Path
from contextlib import contextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, text
from pymongo import MongoClient
from functools import lru_cache
import logging

load_dotenv(Path(__file__).with_name(".env"))
app = FastAPI(title="Observatorio de Valles Centrales")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["GET"], allow_headers=["*"])
log = logging.getLogger(__name__)

@lru_cache
def postgres():
    return create_engine(os.environ["PG_URL"], pool_pre_ping=True, connect_args={"connect_timeout": 10})

@lru_cache
def mongo():
    return MongoClient(os.environ["MONGO_URL"], serverSelectionTimeoutMS=10000)[os.getenv("MONGO_DB", "oaxacaanalisis")]

def query(sql):
    try:
        with postgres().connect() as con:
            return [dict(r) for r in con.execute(text(sql)).mappings()]
    except Exception:
        log.exception("Consulta PostgreSQL fallida")
        raise HTTPException(503, "No se pudo consultar PostgreSQL")

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/municipios")
def municipios():
    return query("SELECT clave_geo, nombre FROM dim_geografia WHERE nivel = 'MUNICIPAL' ORDER BY nombre")

@app.get("/api/indicadores")
def indicadores():
    return query("""
        SELECT g.clave_geo, g.nombre AS municipio, i.codigo_origen AS codigo,
               i.nombre AS indicador, i.categoria, i.unidad, i.fuente_api,
               t.anio, t.periodo, t.tipo_referencia, a.codigo_scian, a.descripcion AS actividad,
               f.valor::double precision AS valor
        FROM fact_indicadores f
        JOIN dim_geografia g ON g.sk_geografia=f.sk_geografia
        JOIN dim_indicador i ON i.sk_indicador=f.sk_indicador
        JOIN dim_tiempo t ON t.sk_tiempo=f.sk_tiempo
        JOIN dim_actividad a ON a.sk_actividad=f.sk_actividad
        WHERE g.nivel='MUNICIPAL'
        ORDER BY g.nombre, i.codigo_origen, t.anio, a.codigo_scian
    """)

@app.get("/api/documentos")
def documentos():
    try:
        db = mongo()
        return {"municipios": list(db.municipios.find({}, {"_id": 0}).sort("nombre", 1)),
                "datos_crudos": db.datos_crudos.count_documents({})}
    except Exception:
        log.exception("Consulta MongoDB fallida")
        raise HTTPException(503, "No se pudo consultar MongoDB")
