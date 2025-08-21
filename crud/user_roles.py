from sqlalchemy.orm import Session
from typing import List, Optional
from models.user_roles import UserRole
from schemas.user_roles import UserRoleCreate, UserRoleUpdate, UserType, RoleName
import json

class UserRoleCRUD:
    def create(self, db: Session, obj_in: UserRoleCreate) -> UserRole:
        """Create a new user role."""
        # Convert permissions list to JSON string for storage
        permissions_json = None
        if obj_in.permissions:
            permissions_json = json.dumps(obj_in.permissions)
        
        db_obj = UserRole(
            user_id=obj_in.user_id,
            user_type=obj_in.user_type,
            role_name=obj_in.role_name,
            permissions=permissions_json
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get(self, db: Session, id: int) -> Optional[UserRole]:
        """Get user role by ID."""
        return db.query(UserRole).filter(UserRole.id == id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100) -> List[UserRole]:
        """Get multiple user roles with pagination."""
        return db.query(UserRole).offset(skip).limit(limit).all()

    def get_by_user_id(self, db: Session, user_id: int) -> Optional[UserRole]:
        """Get user role by user ID."""
        return db.query(UserRole).filter(UserRole.user_id == user_id).first()

    def get_by_user_type(self, db: Session, user_type: UserType) -> List[UserRole]:
        """Get all users of a specific type."""
        return db.query(UserRole).filter(UserRole.user_type == user_type).all()

    def get_by_role_name(self, db: Session, role_name: RoleName) -> List[UserRole]:
        """Get all users with a specific role."""
        return db.query(UserRole).filter(UserRole.role_name == role_name).all()

    def get_filtered(
        self,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 100,
        user_type: Optional[UserType] = None,
        role_name: Optional[RoleName] = None
    ) -> List[UserRole]:
        """Get user roles with filters."""
        query = db.query(UserRole)
        
        if user_type:
            query = query.filter(UserRole.user_type == user_type)
        
        if role_name:
            query = query.filter(UserRole.role_name == role_name)
        
        return query.offset(skip).limit(limit).all()

    def get_admins(self, db: Session) -> List[UserRole]:
        """Get all admin users."""
        return db.query(UserRole).filter(UserRole.role_name == RoleName.ADMIN).all()

    def get_police_users(self, db: Session) -> List[UserRole]:
        """Get all police users."""
        return db.query(UserRole).filter(
            UserRole.user_type.in_([UserType.POLICE, UserType.SECURITY])
        ).all()

    def has_permission(self, db: Session, user_id: int, permission: str) -> bool:
        """Check if user has a specific permission."""
        user_role = self.get_by_user_id(db, user_id)
        if not user_role or not user_role.permissions:
            return False
        
        try:
            permissions = json.loads(user_role.permissions)
            return permission in permissions
        except json.JSONDecodeError:
            return False

    def add_permission(self, db: Session, user_id: int, permission: str) -> Optional[UserRole]:
        """Add a permission to user."""
        user_role = self.get_by_user_id(db, user_id)
        if not user_role:
            return None
        
        try:
            permissions = json.loads(user_role.permissions) if user_role.permissions else []
            if permission not in permissions:
                permissions.append(permission)
                user_role.permissions = json.dumps(permissions)
                db.add(user_role)
                db.commit()
                db.refresh(user_role)
        except json.JSONDecodeError:
            user_role.permissions = json.dumps([permission])
            db.add(user_role)
            db.commit()
            db.refresh(user_role)
        
        return user_role

    def remove_permission(self, db: Session, user_id: int, permission: str) -> Optional[UserRole]:
        """Remove a permission from user."""
        user_role = self.get_by_user_id(db, user_id)
        if not user_role or not user_role.permissions:
            return user_role
        
        try:
            permissions = json.loads(user_role.permissions)
            if permission in permissions:
                permissions.remove(permission)
                user_role.permissions = json.dumps(permissions)
                db.add(user_role)
                db.commit()
                db.refresh(user_role)
        except json.JSONDecodeError:
            pass
        
        return user_role

    def update(self, db: Session, *, db_obj: UserRole, obj_in: UserRoleUpdate) -> UserRole:
        """Update user role information."""
        update_data = obj_in.dict(exclude_unset=True)
        
        # Handle permissions list conversion
        if "permissions" in update_data and update_data["permissions"] is not None:
            update_data["permissions"] = json.dumps(update_data["permissions"])
        
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def remove(self, db: Session, *, id: int) -> UserRole:
        """Delete user role by ID."""
        obj = db.query(UserRole).get(id)
        db.delete(obj)
        db.commit()
        return obj

    def count(self, db: Session) -> int:
        """Count total user roles."""
        return db.query(UserRole).count()

user_role_crud = UserRoleCRUD()