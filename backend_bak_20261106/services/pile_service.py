from sqlalchemy.orm import Session
from models.pile import Pile

def get_pile_by_id(pile_id:int, db:Session):
    return db.query(Pile).filter(Pile.id == pile_id).first()
