import pandas as pd


RESCUE_TYPES = {
    'WR': {
        'breeds': ['Labrador Retriever Mix', 'Chesapeake Bay Retriever', 'Newfoundland'],
        'sex': 'Intact Female',
        'min_age_w': 26,
        'max_age_w': 156
    },
    'MR': {
        'breeds': ['German Shepherd', 'Alaskan Malamute', 'Old English Sheepdog', 'Siberian Husky', 'Rottweiler'],
        'sex': 'Intact Male',
        'min_age_w': 26,
        'max_age_w': 156
    },
    'DR': {
        'breeds': ['Doberman Pinscher', 'German Shepherd', 'Golden Retriever', 'Bloodhound', 'Rottweiler'],
        'sex': 'Intact Male',
        'min_age_w': 20,
        'max_age_w': 300
    }
}

def calc_match_score(row, type):

    score = 0

    breed = str(row.get('breed', '')).lower()
    if any(target.lower() in breed for target in type['breeds']):
        score += 50

    age = row.get('age_upon_outcome_in_weeks', -1)

    if pd.notnull(age):
        if type['min_age_w'] <= age <= type['max_age_w']:
            score += 30
        elif (type['min_age_w'] - 12) <= age <= (type['max_age_w'] + 24):
            # Partial credit if the animal is slightly outside the ideal window
            score += 15

    if row.get('sex_upon_outcome') == type['sex']:
        score += 20

    return score

def rank_animals(df, rescue_type):

    scored_df = df[df['animal_type'] == 'Dog'].copy()

    if rescue_type not in RESCUE_TYPES:
        return df.copy()

    type = RESCUE_TYPES[rescue_type]
    scored_df = df.copy()

   
    def score_row(row):
        return calc_match_score(row, type)
    
    # Apply the weighted scoring algorithm across the dataset
    scored_df['Match Score'] = scored_df.apply(score_row, axis=1)

    scored_df = scored_df[scored_df['Match Score'] > 0]

    scored_df = scored_df.sort_values(
        by=['Match Score', 'age_upon_outcome_in_weeks'], 
        ascending=[False, True]
    )

    cols = ['Match Score'] + [col for col in scored_df.columns if col != 'Match Score']
    return scored_df[cols]