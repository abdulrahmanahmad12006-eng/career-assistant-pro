from src.career_data import CAREER_PROFILES
from src.skills_data import SKILL_DB
from fuzzywuzzy import fuzz

def calculate_match(jd_skills, cv_skills):
    """
    Compares JD skills and CV skills with fuzzy matching support.
    """
    # JD skills is {Canonical: Category}
    # CV skills is {Canonical: Category}
    
    jd_names = set(jd_skills.keys())
    cv_names = set(cv_skills.keys())
    
    if not jd_names:
        return 0.0, {}, {}
        
    # Standard exact match
    intersection = jd_names.intersection(cv_names)
    present = {k: jd_skills[k] for k in intersection}
    
    # Try fuzzy matching for items not in intersection
    remaining_jd = jd_names - intersection
    remaining_cv = cv_names - intersection
    
    missing = {}
    
    for jd_skill in remaining_jd:
        found_fuzzy = False
        for cv_skill in remaining_cv:
            # Check similarity
            ratio = fuzz.ratio(jd_skill.lower(), cv_skill.lower())
            if ratio >= 85: # Threshold for "pretty much the same"
                present[jd_skill] = jd_skills[jd_skill]
                found_fuzzy = True
                break
        
        if not found_fuzzy:
            missing[jd_skill] = jd_skills[jd_skill]
            
    # Calculate score based on JD coverage
    total_jd = len(jd_names)
    match_count = len(present)
    
    score = (match_count / total_jd) * 100
    
    return round(score, 1), missing, present

def recommend_careers(cv_skills):
    """
    Suggests careers based on skill overlap.
    """
    user_skills_set = set(cv_skills.keys())
    recommendations = []
    
    for role, required_skills in CAREER_PROFILES.items():
        req_set = set(required_skills)
        match_count = 0
        matching = []
        
        # Exact + Fuzzy check for recommendations
        for req in req_set:
            if req in user_skills_set:
                match_count += 1
                matching.append(req)
            else:
                # Fuzzy check
                for user_s in user_skills_set:
                    if fuzz.ratio(req.lower(), user_s.lower()) >= 85:
                        match_count += 1
                        matching.append(req)
                        break
        
        total_req = len(req_set)
        if total_req == 0: continue
            
        score = (match_count / total_req) * 100
        
        if match_count >= 1:
            recommendations.append({
                "role": role,
                "score": round(score, 1),
                "matching_skills": matching
            })
            
    recommendations.sort(key=lambda x: x["score"], reverse=True)
    return recommendations[:3]
