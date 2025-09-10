from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse

router:APIRouter = APIRouter()

_user_profiles = {
    "user123": {
        "name": "John Smith",
        "experience_years": 5,
        "skills": ["Python", "Machine Learning", "Data Analysis", "SQL"],
        "location": "Seattle, WA",
        "previous_salary": 85000,
        "education": "Masters in Computer Science"
    },
    "user456": {
        "name": "Sarah Johnson", 
        "experience_years": 8,
        "skills": ["Java", "Spring Boot", "Microservices", "AWS"],
        "location": "San Francisco, CA",
        "previous_salary": 120000,
        "education": "Bachelors in Software Engineering"
    }
}

_interview_results = {
    "user123": {
        "technical_score": 85,
        "communication_score": 90,
        "problem_solving_score": 80,
        "overall_performance": "Strong",
        "interviewer_notes": "Solid technical skills, excellent communication, good problem-solving approach"
    },
    "user456": {
        "technical_score": 95,
        "communication_score": 85,
        "problem_solving_score": 90,
        "overall_performance": "Excellent",
        "interviewer_notes": "Outstanding technical expertise, very strong problem-solving skills"
    }
}

@router.get("/user/{user_id}/profile", response_class=PlainTextResponse )
def fetch_user_profile(user_id: str):
    if user_id in _user_profiles:
        profile = _user_profiles[user_id]
        return (
            f"User Profile:\n"
            f"- Name: {profile['name']}\n"
            f"- Experience: {profile['experience_years']} years\n"
            f"- Skills: {', '.join(profile['skills'])}\n"
            f"- Location: {profile['location']}\n"
            f"- Education: {profile['education']}\n"
            f"- Previous Salary: ${profile['previous_salary']:,}"
        )
    raise HTTPException(status_code=404, detail="User not found")

@router.get("/user/{user_id}/interview", response_class=PlainTextResponse)
def fetch_user_interview_result(user_id: str):
    if user_id in _interview_results:
        result = _interview_results[user_id]
        return (
            f"Interview Results:\n"
            f"- Technical Score: {result['technical_score']}/100\n"
            f"- Communication Score: {result['communication_score']}/100\n"
            f"- Problem Solving Score: {result['problem_solving_score']}/100\n"
            f"- Overall Performance: {result['overall_performance']}\n"
            f"- Notes: {result['interviewer_notes']}"
        )
    raise HTTPException(status_code=404, detail="Interview results not found")
