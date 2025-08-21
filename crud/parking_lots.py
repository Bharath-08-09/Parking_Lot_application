from sqlalchemy.orm import Session
from typing import List, Optional
from models.parking_lots import ParkingLot
from schemas.parking_lots import ParkingLotCreate, ParkingLotUpdate

class ParkingLotCRUD:
    def create(self, db: Session, obj_in: ParkingLotCreate) -> ParkingLot:
        """Create a new parking lot."""
        db_obj = ParkingLot(
            name=obj_in.name,
            address=obj_in.address,
            total_capacity=obj_in.total_capacity,
            available_slots=obj_in.available_slots,
            is_full=obj_in.is_full,
            owner_name=obj_in.owner_name
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get(self, db: Session, id: int) -> Optional[ParkingLot]:
        """Get parking lot by ID."""
        return db.query(ParkingLot).filter(ParkingLot.id == id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> List[ParkingLot]:
        """Get multiple parking lots with pagination."""
        return db.query(ParkingLot).offset(skip).limit(limit).all()

    def get_by_name(self, db: Session, name: str) -> Optional[ParkingLot]:
        """Get parking lot by name."""
        return db.query(ParkingLot).filter(ParkingLot.name == name).first()

    def get_available(self, db: Session) -> List[ParkingLot]:
        """Get parking lots with available spaces (UC3-UC5)."""
        return db.query(ParkingLot).filter(ParkingLot.available_slots > 0).all()

    def get_full_lots(self, db: Session) -> List[ParkingLot]:
        """Get full parking lots."""
        return db.query(ParkingLot).filter(ParkingLot.is_full == True).all()

    def get_by_owner(self, db: Session, owner_name: str) -> List[ParkingLot]:
        """Get parking lots by owner."""
        return db.query(ParkingLot).filter(ParkingLot.owner_name == owner_name).all()

    def update_capacity(self, db: Session, lot_id: int, change: int) -> ParkingLot:
        """Update available slots (UC1, UC2)."""
        lot = self.get(db, lot_id)
        if lot:
            lot.available_slots += change
            if lot.available_slots <= 0:
                lot.available_slots = 0
                lot.is_full = True
            elif lot.available_slots > 0:
                lot.is_full = False
            
            db.add(lot)
            db.commit()
            db.refresh(lot)
        return lot

    def decrease_capacity(self, db: Session, lot_id: int) -> ParkingLot:
        """Decrease available slots by 1 (parking)."""
        return self.update_capacity(db, lot_id, -1)

    def increase_capacity(self, db: Session, lot_id: int) -> ParkingLot:
        """Increase available slots by 1 (unparking)."""
        return self.update_capacity(db, lot_id, 1)

    def update(self, db: Session, *, db_obj: ParkingLot, obj_in: ParkingLotUpdate) -> ParkingLot:
        """Update parking lot information."""
        update_data = obj_in.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        # Update is_full status based on available_slots
        if "available_slots" in update_data or "total_capacity" in update_data:
            db_obj.is_full = db_obj.available_slots <= 0
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def remove(self, db: Session, *, id: int) -> ParkingLot:
        """Delete parking lot by ID."""
        obj = db.query(ParkingLot).get(id)
        db.delete(obj)
        db.commit()
        return obj

    def count(self, db: Session) -> int:
        """Count total parking lots."""
        return db.query(ParkingLot).count()

parking_lot_crud = ParkingLotCRUD()