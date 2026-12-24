import sqlite3
from contextlib import closing
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict
from workflow import ROOT, DATA, assistant, MODEL, EMBED

app = FastAPI(title='Grove Workforce Assistant')
DB = ROOT / 'plan.sqlite3'


class Question(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=800)
    role: str


def saved(key=None, add=True):
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS plan (course TEXT PRIMARY KEY)')
        if key is not None:
            if key not in DATA['courses']:
                raise HTTPException(404, 'Unknown course')
            db.execute('INSERT OR IGNORE INTO plan VALUES (?)' if add else
                       'DELETE FROM plan WHERE course=?', (key,))
        return [r[0] for r in db.execute('SELECT course FROM plan') if r[0] in DATA['courses']]


@app.get('/api/context')
def context():
    return {**DATA, 'saved': saved(), 'mode': MODEL or 'Local demo', 'embedding': EMBED}


@app.post('/api/ask')
def ask(body: Question):
    if body.role not in DATA['roles']:
        raise HTTPException(422, 'Unknown role')
    return assistant.invoke(body.model_dump())


@app.put('/api/plan/{key}')
def enroll(key: str):
    return saved(key)


@app.delete('/api/plan/{key}')
def remove(key: str):
    return saved(key, False)


app.mount('/', StaticFiles(directory=ROOT / 'static', html=True))
