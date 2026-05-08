from app.models.user_preference import UserPreference

def save_preference(db, session_id, course=None, interest=None, mode=None):
    pref = db.query(UserPreference).filter(
        UserPreference.session_id == session_id
    ).first()

    if not pref:
        pref = UserPreference(session_id=session_id)

    if course:
        pref.preferred_course = course
    if interest:
        pref.interest = interest
    if mode:
        pref.mode = mode

    db.add(pref)
    db.commit()


def get_preference(db, session_id):

    # ✅ ADDED (SAFETY CHECK)
    if db is None:
        return None

    return db.query(UserPreference).filter(
        UserPreference.session_id == session_id
    ).first()