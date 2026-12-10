import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("USAJOBS_API_KEY")
EMAIL = os.getenv("USAJOBS_EMAIL")

URL = "https://data.usajobs.gov/api/search"


def get_jobs(keyword="", location="New York, NY"):

    headers = {
        "Host": "data.usajobs.gov",
        "User-Agent": EMAIL,
        "Authorization-Key": API_KEY
    }

    params = {
        "Keyword": keyword,
        "LocationName": location,
        "ResultsPerPage": 20
    }

    response = requests.get(
        URL,
        headers=headers,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    return data["SearchResult"]["SearchResultItems"]

def format_jobs(jobs):

    formatted_jobs = []

    blocked_agencies = [
        "Immigration and Customs Enforcement",
        "Citizenship and Immigration Services",
        "Customs and Border Protection"
    ]

    for job in jobs:
        details = job["MatchedObjectDescriptor"]

        company = details["OrganizationName"]

        if any(agency.lower() in company.lower()
               for agency in blocked_agencies):
            continue

        title = details["PositionTitle"]

        schedules = details.get("PositionSchedule", [])
        job_type = schedules[0]["Name"] if schedules else "Not specified"

        if "intern" in title.lower():
            job_type = "Internship"

        formatted_jobs.append({
            "id": "usa-" + str(details["PositionID"]),
            "title": title,
            "company": company,
            "location": details.get("PositionLocationDisplay", "Not specified"),
            "type": job_type,
            "category": "external",
            "description": details.get("QualificationSummary", "")[:250] + "...",
            "apply_url": details["PositionURI"],
            "source": "USAJOBS"
        })

    return formatted_jobs

# Test the API
if __name__ == "__main__":
    jobs = get_jobs()

    print(f"Found {len(jobs)} jobs")

    for job in jobs:
        details = job["MatchedObjectDescriptor"]

        print(details["PositionTitle"])
        print(details["OrganizationName"])
        print(details["PositionURI"])
        print("--------------------")