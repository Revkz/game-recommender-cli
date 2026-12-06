def calculate_similarity(game_tags, user_likes):
    g_tags = {t.lower().strip() for t in game_tags}
    u_tags = {t.lower().strip() for t in user_likes}
    common = len(g_tags & u_tags)
    total = len(g_tags | u_tags)
    return round((common / total) * 100, 1) if total > 0 else 0.0

def get_all_tags(db):
    tags = set()
    for game in db:
        tags.update(game["tags"])
    return sorted(tags)

def find_recommendations(db, user_likes, user_dislikes, min_rating=0.0):
    recommendations = []
    for game in db:
            if game["rating"] < min_rating:
                continue
            game_tags_lower = {t.lower() for t in game["tags"]}
            if game_tags_lower & user_dislikes:
                continue
            sim = calculate_similarity(game["tags"], user_likes)
            if sim > 0:
                recommendations.append((game["title"], sim, game["rating"]))
    
    ranked = sorted(recommendations, key=lambda x: (x[1], x[2]), reverse=True)
    return ranked[:5]
