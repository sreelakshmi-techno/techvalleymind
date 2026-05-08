def log_action(db, action_type, description):

    try:
        from app.models.action import Action

        log = Action(
            action_type=action_type,
            description=description
        )

        db.add(log)
        db.commit()

    except Exception as e:
        print("LOG ERROR:", e)