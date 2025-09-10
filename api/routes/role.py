from fastapi import APIRouter
from fastapi.responses import PlainTextResponse

router = APIRouter()

_roles = {
    "job001": {
        "job_id": "job001",
        "title": "Senior Data Scientist",
        "min_salary": 90000,
        "max_salary": 130000,
        "median_salary": 110000,
        "required_experience": "3-7 years",
        "location_adjustment": {"Seattle": 1.0, "San Francisco": 1.3, "Austin": 0.9},
        "department": "Data Science"
    },
    "job002": {
        "job_id": "job002",
        "title": "Senior Software Engineer", 
        "min_salary": 110000,
        "max_salary": 160000,
        "median_salary": 135000,
        "required_experience": "5+ years",
        "location_adjustment": {"Seattle": 1.0, "San Francisco": 1.4, "Austin": 0.85},
        "department": "Engineering"
    },
    "job003": {
        "job_id": "job003",
        "title": "Product Manager",
        "min_salary": 100000,
        "max_salary": 150000,
        "median_salary": 125000,
        "required_experience": "4-8 years",
        "location_adjustment": {"Seattle": 1.0, "San Francisco": 1.35, "Austin": 0.9},
        "department": "Product"
    }
}

_incentives = {
    "job001": {
        "signing_bonus": {
            "amount": 15000,
            "description": "One-time signing bonus for data science roles",
            "eligibility": "Strong interview performance required"
        },
        "performance_bonus": {
            "amount": "15-25% of base salary",
            "description": "Annual performance-based bonus for data scientists",
            "eligibility": "All data science employees eligible"
        },
        "research_stipend": {
            "amount": 5000,
            "description": "Annual stipend for conferences and research",
            "eligibility": "Senior data scientists"
        },
        "remote_work": {
            "amount": "Flexible arrangement",
            "description": "Hybrid or fully remote work options",
            "eligibility": "Based on role requirements"
        }
    },
    "job002": {
        "signing_bonus": {
            "amount": 20000,
            "description": "One-time signing bonus for senior engineers",
            "eligibility": "Strong interview performance required"
        },
        "performance_bonus": {
            "amount": "10-20% of base salary",
            "description": "Annual performance-based bonus",
            "eligibility": "All engineering employees eligible"
        },
        "stock_options": {
            "amount": "Equity package",
            "description": "Company stock options vesting over 4 years",
            "eligibility": "Senior level positions"
        },
        "remote_work": {
            "amount": "Flexible arrangement",
            "description": "Hybrid or fully remote work options",
            "eligibility": "Based on role requirements"
        }
    },
    "job003": {
        "signing_bonus": {
            "amount": 12000,
            "description": "One-time signing bonus for product roles",
            "eligibility": "Strong interview performance required"
        },
        "performance_bonus": {
            "amount": "12-22% of base salary",
            "description": "Annual performance-based bonus for product managers",
            "eligibility": "All product employees eligible"
        },
        "innovation_bonus": {
            "amount": "Up to $10,000",
            "description": "Bonus for successful product launches",
            "eligibility": "Product managers leading successful launches"
        },
        "remote_work": {
            "amount": "Flexible arrangement",
            "description": "Hybrid or fully remote work options",
            "eligibility": "Based on role requirements"
        }
    }
}

@router.get("/role/{job_id}", response_class=PlainTextResponse)
def get_current_role(job_id: str):
    if job_id in _roles:
        role = _roles[job_id]
        return (
            f"Current Role: {role['title']} (Job ID: {role['job_id']})\n"
            f"- Department: {role['department']}\n"
            f"- Salary Range: ${role['min_salary']:,} - ${role['max_salary']:,}\n"
            f"- Median Salary: ${role['median_salary']:,}\n"
            f"- Required Experience: {role['required_experience']}\n"
            f"- Location Adjustments Available: {', '.join(role['location_adjustment'].keys())}"
        )
    return f"Job ID '{job_id}' not found. Available job IDs: {', '.join(_roles.keys())}"

@router.get("/role/{job_id}/incentives", response_class=PlainTextResponse)
@router.get("/role/{job_id}/incentives/{incentive_type}", response_class=PlainTextResponse)
def get_incentive(job_id: str, incentive_type: str = "all"):
    if job_id not in _incentives:
        return f"No incentives found for job ID '{job_id}'. Available job IDs: {', '.join(_incentives.keys())}"
    job_incentives = _incentives[job_id]
    if incentive_type == "all":
        incentives_list = []
        for key, incentive in job_incentives.items():
            incentive_name = key.replace('_', ' ').title()
            incentives_list.append(f"- {incentive_name}: {incentive['description']} (Amount: {incentive['amount']})")
        return f"Available Incentives for Job ID {job_id}:\n" + "\n".join(incentives_list)
    elif incentive_type in job_incentives:
        incentive = job_incentives[incentive_type]
        incentive_name = incentive_type.replace('_', ' ').title()
        return (
            f"Incentive for Job ID {job_id}: {incentive_name}\n"
            f"- Description: {incentive['description']}\n"
            f"- Amount: {incentive['amount']}\n"
            f"- Eligibility: {incentive['eligibility']}"
        )
    else:
        available_incentives = ', '.join(job_incentives.keys())
        return f"Incentive type '{incentive_type}' not found for job ID '{job_id}'. Available incentives: {available_incentives}"
