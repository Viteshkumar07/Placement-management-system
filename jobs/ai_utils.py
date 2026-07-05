import pdfplumber
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

# Load English tokenizer, tagger, parser and NER
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    # Fallback if model is not downloaded (should be downloaded via command)
    nlp = spacy.blank("en")

def extract_text_from_pdf(pdf_file):
    text = ""
    try:
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + " "
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text.lower()

def extract_skills_with_spacy(text, required_skills):
    """
    Extract skills from text using spaCy for tokenization and lemmatization,
    then checking against required skills.
    """
    doc = nlp(text)
    # Extract noun phrases and lemmatized tokens
    extracted_terms = set([token.lemma_.lower() for token in doc if not token.is_stop and not token.is_punct])
    extracted_phrases = set([chunk.text.lower() for chunk in doc.noun_chunks])
    
    found_skills = []
    missing_skills = []
    
    for skill in required_skills:
        skill_name = skill.name.lower()
        # If the skill is a multi-word phrase, check noun chunks or exact regex
        if len(skill_name.split()) > 1:
            if skill_name in extracted_phrases or re.search(r'\b' + re.escape(skill_name) + r'\b', text):
                found_skills.append(skill.name)
            else:
                missing_skills.append(skill.name)
        else:
            # Single word skill
            if skill_name in extracted_terms or re.search(r'\b' + re.escape(skill_name) + r'\b', text):
                found_skills.append(skill.name)
            else:
                missing_skills.append(skill.name)
                
    return found_skills, missing_skills

def calculate_similarity_sklearn(resume_text, required_skills):
    """
    Use TF-IDF and Cosine Similarity to calculate a match score.
    """
    if not resume_text.strip() or not required_skills:
        return 0.0

    required_skills_text = " ".join([skill.name.lower() for skill in required_skills])
    
    vectorizer = TfidfVectorizer(stop_words='english')
    try:
        tfidf_matrix = vectorizer.fit_transform([required_skills_text, resume_text])
        cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
        similarity_score = cosine_sim[0][0] * 100
        return round(similarity_score, 2)
    except ValueError:
        # Happens if vocabulary is empty
        return 0.0

def calculate_match(pdf_file, required_skills_qs):
    """
    Calculates a match percentage using both direct skill extraction and cosine similarity.
    """
    if not required_skills_qs.exists() or not pdf_file:
        return 0.0, []

    text = extract_text_from_pdf(pdf_file)
    required_skills = list(required_skills_qs)
    
    # Extract explicit skills
    found_skills, missing_skills = extract_skills_with_spacy(text, required_skills)
    
    # Calculate explicit skill coverage
    total_required = len(required_skills)
    explicit_match_percentage = (len(found_skills) / total_required) * 100 if total_required > 0 else 0.0
    
    # Calculate contextual similarity using sklearn
    contextual_similarity = calculate_similarity_sklearn(text, required_skills)
    
    # Combine the scores (e.g., 70% weight to explicit skills, 30% to contextual similarity)
    final_match_score = (explicit_match_percentage * 0.7) + (contextual_similarity * 0.3)
    
    # Cap at 100%
    final_match_score = min(final_match_score, 100.0)
    
    return round(final_match_score, 2), missing_skills

def check_eligibility(student_profile, job):
    """
    Checks if a student meets the strict academic criteria for a job.
    """
    if job.minimum_gpa > 0 and student_profile.gpa < job.minimum_gpa:
        return False
        
    if job.minimum_attendance > 0 and student_profile.attendance_percentage < job.minimum_attendance:
        return False
        
    if job.required_certifications:
        student_certs = [c.lower() for c in student_profile.certifications]
        for req_cert in job.required_certifications:
            if req_cert.lower() not in student_certs:
                return False
                
    return True

def process_application(application):
    """
    Processes an application, calculating eligibility and AI match scores.
    """
    student_profile = application.student
    job = application.job
    
    # 1. Check strict academic eligibility
    is_eligible = check_eligibility(student_profile, job)
    application.eligibility_status = is_eligible
    
    # 2. AI Resume Matching
    if student_profile.resume_pdf:
        match_score, missing = calculate_match(student_profile.resume_pdf, job.required_skills.all())
        application.match_percentage = match_score
        application.missing_skills = missing
    else:
        application.match_percentage = 0.0
        application.missing_skills = [s.name for s in job.required_skills.all()]
        
    application.save()
    return application
