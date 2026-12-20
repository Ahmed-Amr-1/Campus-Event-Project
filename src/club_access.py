from flask import g

def allowed_rows(rows, key="ClubID"):
    if not hasattr(g, "club_ids"):
        return rows
    return [row for row in rows if row[key] in g.club_ids]


