from fastapi import Depends, FastAPI, HTTPException
from schemas import Todo as TodoSchema, TodoCreate
from sqlalchemy.orm import Session
from database import Base, SessionLocal,engine
from models import Todo

Base.metadata.create_all(bind=engine)
app = FastAPI()

# Dependency to get DB session

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#post create TODO

@app.post("/todos/", response_model=TodoSchema)
def create_Todo(todo:TodoCreate, db: Session = Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

#get all TODOs

@app.get("/todos/", response_model=list[TodoSchema])
def read_Todos(db: Session = Depends(get_db)):
    return db.query(Todo).all()

#get TODO by id

@app.get("/todos/{todo_id}", response_model=TodoSchema)
def read_Todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not there")
    return todo

#update TODO by id

@app.put("/todos/{todo_id}", response_model=TodoSchema)
def update_Todo(todo_id:int, updated:TodoCreate, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not there")
    for key, value in updated.dict().items():
        setattr(todo, key, value)
    db.commit()
    db.refresh(todo)
    return todo

#Delete TODO by id
@app.delete("/todos/{todo_id}")
def delete_Todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not there")
    db.delete(todo)
    db.commit()
    return ({"detail": "Todo deleted successfully"})


   